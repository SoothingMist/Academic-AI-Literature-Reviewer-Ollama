import sys

from openai import OpenAI
import os
from email_validator import EmailNotValidError, validate_email

#MODEL = "grok-4.20-0309-reasoning"
MODEL = "grok-4.20-0309-non-reasoning"

LLM_SERVER = OpenAI(
    api_key=os.environ["XAI_API_KEY"], # system variable holding your Grok API key
    base_url="https://api.x.ai/v1",    # web address of the API's entry point
)

TEMPERATURE = 0.0 # near-deterministic token choice
DATABASE_DIRECTORY = "./Database"
WEBPAGE = "search_results.html"
BATCH_SIZE = 10 # number of abstracts to analyze at a time

START_YEAR = 2020
END_YEAR = 2026
QUOTED_PHRASE = '"fall armyworm"'
# USER_PROMPT = \
#   f"""Question:
#
#       Separating genuine early crop stress and {QUOTED_PHRASE} larval activity
#       from ambient temperature shifts, cloud cover, and canopy shading is one of the
#       biggest hurdles in open-field thermal imaging. What is a good means of managing
#       environmental noise in thermal signatures? The goal is to isolate early crop stress and
#       {QUOTED_PHRASE} larval activity from shifting ambient temperatures, canopy shading, and
#       microclimate variations in open-field maize plots.
#
#       Constraints:
#
#        - Restrict paper retrieval dates to the years {START_YEAR} through {END_YEAR} inclusive.
#        - Attach the retrieval date range to the end of each search query by using this format:
#          "(start year , end year)"
#        - Do not create search queries that contain boolean operators.
#        - Use a word or phrase only once all search queries generated throughout this process.
#        - Where {QUOTED_PHRASE} appears in a query, the phrase must retain the straight quote marks.
#   """

USER_PROMPT = \
  f"""Question:

      How can we separate genuine early crop stress and {QUOTED_PHRASE} larval activity
      from ambient temperature shifts, cloud cover, and canopy shading while applying
      thermal imaging?

      Constraints:

       - Restrict paper retrieval dates to the years {START_YEAR} through {END_YEAR} inclusive.
       - Attach the retrieval date range to the end of each search query by using this format:
         "(start year , end year)"
       - Do not create search queries that contain boolean operators.
       - Use a word or phrase only once all search queries generated throughout this process.
       - Where {QUOTED_PHRASE} appears in a query, the phrase must retain the straight quote marks.
  """

# Counters. Not for user modification.
TOTAL_INPUT_TOKENS = 0
TOTAL_OUTPUT_TOKENS = 0

# Email address for request headers.
# If this is not valid, you could end up cut off.
EMAIL = "<your email address goes here>"
try:
  # check_deliverability=True queries DNS to ensure the domain accepts mail
  validate_email(EMAIL, check_deliverability=True)
except EmailNotValidError as e:
  print("EMAIL is invalid in configuration.py")
  print(e)
  sys.exit(1)
