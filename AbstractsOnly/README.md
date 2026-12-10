
# Abstract Search, Download, Analyze, Summarize

This sub-project is a simplified version of the full-paper version. It does not attempt a full literature review. Rather, it searches for open-access papers, dissertations, books, and other documents. Then it downloads their abstracts, and provides an overall summary. (Presently, only papers are included.) Results are found in the Database directory. See the html and md files. When starting a new run, rename the Database directory. configuration.py holds variables such as the user prompt.

There are two versions: One for Ollama and another for Grok. The Ollama version is not nearly as far advanced as the one for Grok. The reason is that Ollama, with the equipment on hand, took hours to work with just a few abstracts. That is not a solution for moving a project forward at a reasonable pace.

The equipment on hand is a low-end computer, relative to this type of application.
  - Brand: Dell Alienware Aurora R9
  - OS:  Windows 11 - Fully Updated - 64Bit x64
  - CPU: Intel Core i9-9900K 3.60GHz
  - RAM: 32.0GB
  - GPU: NVIDIA GeForce RTX 2060 6GB Memory

Another solution tried was renting time on a cloud-host's computer. That proved to be unworkable for the following reasons, depending on the host (tried several):
  - system far too difficult to interface with and use
  - required rewriting code so it is totally non-portable
  - code has to be packaged in ways that are difficult to manage
  - resources required by the project were never available
  - have to pay hefty fees even when no code is running

The chosen solution recognized that many AI model producers operate their models in such a way that they can be accessed via API. One pays only for the tokens used, although it is possible to also rent storage space. The only rewriting that is required is the code that interfaces with the model's API. Converting from Ollama to Grok was trivial. Chose Grok because I personally am most impressed with results from its reasoning and non-reasoning models. The cost has been small. After a learning process, summarizing 245 abstracts, and then summarizing 500 abstracts, the cost was only $US5.35. This compares well with having to pay $US6,000-7,000 for a suitable purpose-built AI computer, or even higher, $US20,000 for something that will run very large models. See this discussion on the capabilities of various purpose-built computers by [MicroCenter](https://www.microcenter.com/site/products/ai-computers-and-workstations.aspx).
