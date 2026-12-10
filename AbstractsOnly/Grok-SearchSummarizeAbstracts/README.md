
# A Grok API Application
# Abstract Search, Download, Analyze, Summarize

Here is the [Grok](https://console.x.ai) version of of this sub-project. For now, it looks at four different repositories of peer-reviewed open-access papers that enable direct programmatic download.

Grok pricing is fairly low for these two models:

 | MODEL                         |  Price per Million Input Tokens |   Price per Million Output Tokens |
 | :--- | :--- | :--- |
 | grok-4.20-0309-non-reasoning  |   $1.2500                        |    $2.5000 |
 | grok-4.20-0309-reasoning      |   $1.2500                        |    $2.5000 |
  
Have only used the non-reasoning model so far. The reasoning model also charges for reasoning tokens so it is actually more expensive to use. If you want to have a go at the Grok API, [see their quickstart](https://docs.grok.com/developers/quickstart). Beyond that, their chatbot is very good at giving examples and answering questions.

On-Hand equipment is still used but it reaches out over the internet to the Grok model for AI model access. In that way, local equipment can be employed while taking advantage of top-level AI models. The range of users and equipment is thus increased, while incurring relatively low costs for this kind of application. Other model providers also offer API services. It just so happens that I like Grok.

##Difference Between Reasoning and Non-Reasoning Models

Asked Grok about the difference. Here is its reply:

The core difference between a reasoning LLM and a non-reasoning (standard) LLM is how they spend compute time and generate answers: reasoning models use extra "thinking" steps at inference time to break down problems and self-check before responding, while non-reasoning models generate answers directly in a single pass.

How They Work

• Reasoning LLMs (also called thinking models or large reasoning models): Post-trained—often using reinforcement learning—to generate intermediate "thinking tokens" or chain-of-thought steps before giving a final answer. They can plan, test approaches, catch mistakes, and backtrack on earlier steps.

• Non-reasoning LLMs (standard LLMs): Generate responses directly by predicting tokens in a single forward pass based on patterns learned during training. Opinions are mixed on how much implicit logic non-reasoning models perform versus basic pattern matching, though they generally lack explicit multi-step self-correction before outputting text.

Key Trade-offs

• Speed & Latency: Non-reasoning models respond much faster because they do not spend extra time generating hidden reasoning steps. Reasoning models take longer, especially on harder prompts that require more thinking tokens.

• Cost: Non-reasoning models are generally cheaper per request. Reasoning models can cost significantly more because you pay for extra inference compute and intermediate thinking tokens.

• Accuracy on Hard Tasks: Reasoning models usually perform much better on multi-step logic, math, complex coding, and scientific analysis. For straightforward tasks like basic summarization, translation, or casual chat, non-reasoning models are often fast, practical, and sufficient.

