
import time
import shlex
import requests
import configuration
from typing import List, Dict, Optional
from datetime import datetime, timezone


# =============================================================================
# API CLIENTS
# =============================================================================

class OpenAlexClient:
  def __init__(self):
    self.base_url = "https://api.openalex.org"
    self.email = configuration.EMAIL
    self.results_per_page = 25
    self.max_pages = 2
    self.rate_limit_delay = 0.2

  def search(self, query: str):
    limit = self.results_per_page
    start_time = time.time()
    papers, error = [], None

    # Refine the query.
    start_date = None
    end_date = None
    index = query.rfind('(')
    if index >= 0:
      query_text = query[0 : index].strip()
      start_date = query[index + 1 : index + 5].strip()
      end_date = query[query.rfind(',') + 1 : query.rfind(')')].strip()
      query = f'{query_text}'
    #print(f"Searching OpenAllex for: '{query}' ...")

    try:
      total_to_fetch = min(limit, self.results_per_page * self.max_pages)
      page = 1
      while len(papers) < total_to_fetch:
        params = {"search": query, "per_page": min(self.results_per_page, total_to_fetch - len(papers)),
                  "page": page, "sort": "cited_by_count:desc",
                  "select": "id,doi,title,authorships,publication_year,primary_location,"
                            "cited_by_count,type,abstract_inverted_index,open_access,biblio"
                  }
        # Only sent when configured — an empty mailto is worse than none.
        if self.email: params["mailto"] = self.email
        if start_date and end_date:
          params["filter"] =\
            f"from_publication_date:{start_date}-01-01,to_publication_date:{end_date}-12-31"
        resp = requests.get(f"{self.base_url}/works", params=params, timeout=30)
        if resp.status_code != 200:
          error = f"HTTP {resp.status_code}: {resp.text[:200]}"
          break
        data = resp.json()
        results = data.get("results", [])
        if not results: break
        for item in results:
          packet = {
            "title": item['title'],
            "abstract": self._reconstruct_abstract(item.get("abstract_inverted_index")),
            "download_link": item['primary_location']['pdf_url']}
          papers.append(packet)
        if page * self.results_per_page >= data.get("meta", {}).get("count", 0):
          break
        page += 1
        if len(papers) < total_to_fetch:
          time.sleep(self.rate_limit_delay)
    except requests.exceptions.Timeout:
      error = "Timed out"
    except requests.exceptions.ConnectionError:
      error = "Connection failed"
    except Exception as e:
      error = str(e)
    return papers


  def _reconstruct_abstract(self, inv_idx: Optional[Dict]) -> Optional[str]:
    if not inv_idx:
      return None
    try:
      positions = []
      for word, posns in inv_idx.items():
        for p in posns:
          positions.append((p, word))
      positions.sort()
      return " ".join(w for _, w in positions)
    except Exception:
      return None


class EuropePMCClient:
  """Europe PMC — free, no auth, 10 req/s. Strong for biomedical + preprints."""
  def __init__(self):
    self.base_url = "https://www.ebi.ac.uk/europepmc/webservices/rest"
    self.email = configuration.EMAIL
    self.results_per_page = 25
    self.max_pages = 2
    self.rate_limit_delay = 0.15

  def search(self, query: str):
    start_time = time.time()
    papers, error = [], None

    # Refine the query.
    index = query.rfind('(')
    if index >= 0:
      query_text = query[0 : index].strip()
      start_date = query[index + 1 : index + 5].strip()
      end_date = query[query.rfind(',') + 1 : query.rfind(')')].strip()
      query = f'{query_text} AND PUB_YEAR:[{start_date} TO {end_date}]'
    query += " AND OPEN_ACCESS:y"
    #print(f"Searching EuropePMC for: '{query}' ...")

    try:
      total_to_fetch = min(50, self.results_per_page * self.max_pages)
      cursor_mark = "*"
      while len(papers) < total_to_fetch:
        params = {
          "query": query,
          "resultType": "core",
          "format": "json",
          "pageSize": min(self.results_per_page, total_to_fetch - len(papers)),
          "cursorMark": cursor_mark,
          "sort": "CITED desc",
        }
        resp = requests.get(f"{self.base_url}/search", params=params, timeout=30)
        if resp.status_code != 200:
          error = f"HTTP {resp.status_code}: {resp.text[:200]}"
          break
        data = resp.json()
        results = data.get("resultList", {}).get("result", [])
        if not results: break
        for item in results:
          packet = {
            "title": item['title'],
            "abstract": item['abstractText'],
            "download_link": item['fullTextUrlList']['fullTextUrl'][0]['url']}
          papers.append(packet)
        next_cursor = data.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor_mark: break
        cursor_mark = next_cursor
        if len(papers) < total_to_fetch:
          time.sleep(self.rate_limit_delay)
    except requests.exceptions.Timeout:
      error = "Timed out"
    except requests.exceptions.ConnectionError:
      error = "Connection failed"
    except Exception as e:
      error = str(e)
    return papers


class CrossrefClient:
  """Crossref REST API — free, no auth, mailto for polite pool (10 req/s)."""
  def __init__(self):
    self.base_url = "https://api.crossref.org/works"
    self.email = configuration.EMAIL
    self.results_per_page = 25
    self.max_pages = 2
    self.rate_limit_delay = 0.15

  def is_open_access(self, work_message: dict) -> bool:
    OPEN_PREFIXES = (
      "http://creativecommons.org",
      "https://creativecommons.org",
      "http://creativecommons.org",
      "https://creativecommons.org",
    )

    now = datetime.now(timezone.utc)
    for lic in work_message.get("license", []):
      url_str = lic.get("URL", "").lower()
      version = lic.get("content-version", "")
      start_str = lic.get("start", {}).get("date-time")

      if url_str.startswith(OPEN_PREFIXES) and version in (
          "vor",
          "am",
          "unspecified",
          "",
      ):
        if not start_str:
          return True
        start_dt = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
        if start_dt <= now:
          return True
    return False

  def search(self, query: str):
    start_time = time.time()
    papers, error = [], None

    # Refine the query.
    start_date = None
    end_date = None
    index = query.rfind('(')
    query_text = ""
    if index >= 0:
      query_text = query[0 : index].strip()
      start_date = query[index + 1 : index + 5].strip()
      end_date = query[query.rfind(',') + 1 : query.rfind(')')].strip()
    else: query_text = query

    # Perform the actual search.
    headers = {"User-Agent": f"MyResearchScript/1.0 (mailto:{self.email})"}
    search_filter = None
    if start_date and end_date:
      search_filter = f"has-abstract:true,has-license:true,from-pub-date:{start_date},until-pub-date:{end_date}"
    else:
      search_filter = f"has-abstract:true,has-license:true"

    params = {
      # Search across bibliographic metadata (includes abstract, title, authors, etc.)
      "query.bibliographic": f'{query_text}',
      # Filter to works that actually contain an abstract and license and
      # papers within a range of years
      "filter": search_filter,
      # Limit number of results returned (max 1000 per request)
      "rows": 300,
      # Return only the fields you need to keep responses fast and lightweight
      "select": "title,abstract,published,license,link",
      # Sort the data by relevance to query
      "sort": "relevance",
      # Start deep paging with '*'
      "cursor": "*"
    }

    oa_papers = []
    target_count = 50  # Stop once we collect 200 open-access matches

    while len(oa_papers) < target_count:
      response = requests.get(self.base_url, params=params, headers=headers, timeout=30)
      response.raise_for_status()

      # Safety check in case Crossref returns an error page
      if "application/json" not in response.headers.get("Content-Type", ""):
        raise ValueError(
          f"Expected JSON, got {response.headers.get('Content-Type')}"
        )

      message = response.json()["message"]
      items = message.get("items", [])

      # Stop if there are no more results
      if not items: break

      for item in items:
        if "title" in item and "abstract" in item and 'link'in item:
          if self.is_open_access(item):
            packet = {
              "title": item["title"][0],
              "abstract": item["abstract"],
              "download_link": item['link'][0]['URL']}
            oa_papers.append(packet)
            if len(oa_papers) >= target_count: break

      # Advance the cursor for the next page
      next_cursor = message.get("next-cursor")
      if not next_cursor or next_cursor == params["cursor"]: break
      params["cursor"] = next_cursor
      time.sleep(3)


    return oa_papers


class ArxivClient:

  # Arxiv API — free, no auth, mailto for polite pool (3 sec request delay).

  def __init__(self):
    self.base_url = "https://arxiv.org/search"
    self.email = configuration.EMAIL
    self.results_per_page = 25
    self.max_pages = 2
    self.rate_limit_delay = 0.15

  def search(self, query: str):
    papers = self.search_arxiv(query)
    return papers

  def search_arxiv(self, query: str):

    # Search arXiv for papers associated with a query.
    # An alternative method for searching Arxiv is given in:
    # https://github.com/cywu92/PaperCrawler

    import arxiv
    import urllib.request

    # Create a custom User-Agent identifying your script name and email address.
    CUSTOM_USER_AGENT = f"MyResearchScript/1.0 (mailto:{self.email})"

    # Override the default URL opener globally for the current Python session.
    # Any request sent via the arxiv library carries the CUSTOM_USER_AGENT identity header.
    opener = urllib.request.build_opener()
    opener.addheaders = [('User-Agent', CUSTOM_USER_AGENT)]
    urllib.request.install_opener(opener)

    # Initialize the arXiv client
    client = \
      arxiv.Client(page_size=self.results_per_page,  # max papers per page
                   delay_seconds=self.rate_limit_delay,  # seconds of delay between requests
                   num_retries=3  # max network retries
                   )

    # Refine the query.
    index = query.rfind('(')
    if index >= 0:
      query_text = query[0 : index].strip()
      start_date = query[index + 1 : index + 5].strip() + "01010000"
      end_date = query[query.rfind(',') + 1 : query.rfind(')')].strip() + "12312359"
      #query = f'(ti:{query_text} OR abs:{query_text}) AND submittedDate:[{start_date} TO {end_date}]'

      # Given the user and system prompts and the way Grok generates repository queries,
      # this approach to generating the repository query seems best.
      # Assumed: One quoted part that appears at the start of the query.
      #          There is a quoted part.
      # This is highly restrictive but the code can grow as use cases grow.
      #query_parts = [chunk.strip() for chunk in query_text.split('"') if chunk.strip()]
      query_parts = shlex.split(query_text)
      query = ""
      if len(query_parts) >= 1:
        if len(query_parts) == 1:
          if query_parts[0].find(' ') < 0:
            query = f'(ti:{query_parts[0]}* OR abs:{query_parts[0]}*'
          else:
            query = f'(ti:"{query_parts[0]}" OR abs:"{query_parts[0]}"'
        else:
          if query_parts[0].find(' ') < 0:
            query_component = f'(ti:{query_parts[0]}*'
          else:
            query_component = f'(ti:"{query_parts[0]}"'
          for part in query_parts[1:]:
            if part.find(' ') < 0:
              query_component += f' AND ti:{part}*'
            else:
              query_component += f' AND ti:"{part}"'
          query = '(' + query_component + ') OR '
          query_component = query_component.replace('ti:', 'abs:')
          query += query_component + ")"
        query += f') AND submittedDate:[{start_date} TO {end_date}]'
      else:
        print("ArxivClient: No query provided")
        return None
    else:
      return None

    #print(f"Searching Arxiv for: '{query}' ...")

    # Execute the search.
    search = arxiv.Search(
      query=query,
      max_results=self.results_per_page,
      sort_by=arxiv.SortCriterion.Relevance
    )

    # Process the search results.
    search_results = []
    for result in client.results(search):
      if result.title and result.summary and result.pdf_url:
        # Clean the title to make a safe filename
        safe_title = "".join(c for c in result.title if c.isalnum() or c in (" ", "_", "-")).rstrip()
        result.title = safe_title
        packet =\
          {"title": result.title, "abstract": result.summary, "download_link": result.pdf_url}
        search_results.append(packet)

    return search_results
