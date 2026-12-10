
# A Grok API Application
# Abstract Search, Download, Analyze, Summarize

This sub-project is a simplified version of the full-paper version.
It does not attempt a full literature review.
Rather, it searches for papers, downloads their abstracts, and provides a summary.
The focus is on open-access peer-reviewed documents.
As much as possible, documents hidden behind a paywall are ignored.
As time permits, more repositories are added to the search queue.

The overall process result is a summary of what the abstracts contain and a review of each abstract.
See the Database directory for that report and a webpage pointing to the full papers.
Save that directory's contents to a new directory before stating a new run.
Much confusion and overwriting will occur otherwise.
See configuration.py for various user-level settings, including the user prompt.

## Why Grok?
If I am so interested in open-access, why have I used a fee-based AI that can only be accessed via the internet?
Tried the example used in this posting on my local equipment using the open-access Ollama and qwen3:8b.
The process took hours, an overnight run, on the following system:
  Dell Alienware Aurora R9
  OS:  Windows 11 - Fully Updated - 64Bit x64
  CPU: Intel Core i9-9900K 3.60GHz
  RAM: 32.0GB
  GPU: NVIDIA GeForce RTX 2060 6GB Memory

Realized this is not suitable for moving a project forward that makes multiple runs.
Decided something better was needed. Companies like MicroCenter sell a variety of AI-specific computers.
Have a look at their discussion: https://www.microcenter.com/site/products/ai-computers-and-workstations.aspx.
What it came down to for this application was an expenditure of $US6000-7000 to outfit a minimal setup.
Another solution was needed. Grok pricing is fairly low:
  MODEL                             Price per Million Input Tokens    Price per Million Output Tokens
  grok-4.20-0309-non-reasoning      $1.2500                           $2.5000
  grok-4.20-0309-reasoning          $1.2500                           $2.5000
About 4100 tokens are used per abstract.

One's local computer is still used but it reaches out over the internet to the Grok model for AI heavy lifting.
In that way, very inexpensive local equipment can be employed while taking advantage of top-level AI models.
The range of users and equipment is thus increased, while incurring relatively low costs for this kind of application.
Other model providers also offer API services. It just so happens that I like Grok.

## Why not rent time on someone else's computers?
Found other companies' computer systems to be unsuitable for various reasons.
  - needed resources never available
  - required to pay cost of running even when nothing running
  - had to convert code in non-portable ways
  - system very difficult to use, even at basic level
