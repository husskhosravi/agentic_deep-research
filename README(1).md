# Deep Research Agent

A multi-agent deep research pipeline built with the OpenAI Agents SDK. Give it a question and a team of specialised agents will plan a set of web searches, run them in parallel, synthesise the findings into a detailed report, and email that report to you. The whole thing runs behind a simple Gradio web interface.

Built while working through Ed Donner's Agentic AI Engineering course, then rebuilt from scratch as a standalone project so I could understand each moving part.

## Overview

The core idea is to orchestrate the workflow in plain Python rather than handing control to a single large language model. Each step is a separate call to `Runner.run()`, and each agent has one clearly defined job. This keeps the system predictable, easy to debug, and easy to extend.

## Architecture

```mermaid
flowchart LR
    Q[User query] --> P[Planner Agent]
    P -->|search plan| S[Search Agents<br/>run in parallel]
    S -->|summaries| W[Writer Agent]
    W -->|markdown report| E[Email Agent]
    E --> M[Email via SMTP]
    W -.-> U[Gradio UI]
```

Four agents, each with a single responsibility:

1. **Planner Agent** takes the user's question and decides which web searches will best answer it. It returns a structured plan of search terms, each with a short reason.
2. **Search Agent** runs one web search and summarises the result in a few hundred words. Several copies run at once, one per planned search.
3. **Writer Agent** receives the original question and all the search summaries, then writes a long, structured markdown report.
4. **Email Agent** converts the report into clean HTML and sends it over SMTP using an email tool.

A `ResearchManager` class ties these together and streams progress updates back to the interface as each stage completes.

## How it works

**Code orchestration.** The control flow lives in `research_manager.py`, not inside a model. Python decides the order of operations and passes data between the agents. The agents only handle the language work.

**Structured outputs.** The Planner and Writer agents return Pydantic models rather than free text. Forcing a schema at each boundary removes brittle string parsing, and the output of one agent drops cleanly into the input of the next.

**Parallel searches.** All planned searches run concurrently with `asyncio.gather`, so a five search plan takes roughly as long as a single search instead of five times as long.

**Forced tool use.** The Search Agent is configured with `tool_choice="required"` so it always performs a real web search instead of answering from the model's memory.

**Tracing.** Every run is wrapped in a trace, so the full multi-agent flow can be inspected in the OpenAI trace viewer, shown below.

## Tracing

Every run is recorded as an OpenAI trace, where each agent call and tool call becomes a timed span. This is the most useful tool for understanding and debugging a multi-agent system: rather than guessing what happened, you can see the exact order of operations, how long each step took, and where anything went wrong. Traces are viewable at [platform.openai.com/traces](https://platform.openai.com/traces).

Here is a real run of this pipeline:

![OpenAI trace of a full research run](assets/research-trace.png)

Reading it top to bottom mirrors the code orchestration exactly:

- **Planner Agent** runs first and finishes quickly (around 2.7 seconds), producing the search plan.
- **Five Search Agents** run next. Because the code launches them together with `asyncio.gather`, they overlap in time rather than running one after another, so the total wait is closer to the slowest single search than the sum of all five. One search here took 81 seconds while the others finished in a few seconds, a good reminder that a single slow web response can dominate a run.
- **Writer Agent** runs once every summary is back, taking around 25 seconds to produce the full report.
- **Email Agent** runs last. Its span contains a nested `send_email_tool` call, the point where the report is converted to HTML and sent over SMTP.

Each `POST /v1/responses` row is the underlying model call made by that agent.

## Tech stack

- OpenAI Agents SDK for the agents, tools, and runner
- Pydantic for structured outputs
- Gradio for the web interface
- SMTP for email delivery (e.g. Gmail with an app password), Pushover for optional push notifications
- uv for environment and dependency management

## Getting started

### Prerequisites

- Python 3.12 or newer
- An OpenAI API key
- An email account with SMTP access and an app password, e.g. Gmail (only needed for the email step)

### Install

This project uses [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/husskhosravi/agentic_deep-research.git
cd agentic_deep-research
uv sync
```

Prefer pip? Use `pip install -r requirements.txt` instead.

### Configure

Copy the example environment file and fill in your own values:

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=your-openai-key
EMAIL_ADDRESS=you@gmail.com
EMAIL_SMTP_SERVER=smtp.gmail.com
EMAIL_APP_PASSWORD=your-app-password
PUSHOVER_USER=your-pushover-user-key
PUSHOVER_TOKEN=your-pushover-app-token
```

### Run

```bash
uv run python deep_research.py
```

A browser tab opens with the interface. Type a question, press Run, and watch the status updates as the report is built and emailed.

## Project structure

```
agentic_deep-research/
├── deep_research.py       # Gradio entry point
├── research_manager.py    # Orchestrates the four agents
├── planner_agent.py       # Plans the web searches
├── search_agent.py        # Runs and summarises one search
├── writer_agent.py        # Writes the final report
├── email_agent.py         # Sends the report as HTML
├── messenger.py           # Email (SMTP) and Pushover helpers
├── assets/
│   └── research-trace.png # Example trace (see Tracing)
├── pyproject.toml
├── requirements.txt
└── .env.example
```

## What I learned

- **Orchestrating in code beats one giant prompt.** Keeping the control flow in Python made the system far more reliable than asking a single model to manage everything. Each agent has a short, focused prompt, and I can reason about the flow like ordinary software.
- **Structured outputs are the glue.** Returning Pydantic models from each agent removed all the fragile string handling I would otherwise need. The schema is the contract between stages.
- **Async made a real difference.** Running the searches concurrently rather than sequentially cut the wait time noticeably, and was a good practical use of `asyncio.gather` in an agent setting.
- **Forcing tool use matters.** Without `tool_choice="required"` the search agent would sometimes answer from memory instead of actually searching, which defeats the purpose.
- **Hosted tools are convenient but not free.** The OpenAI `WebSearchTool` is quick to wire up, but it costs per call and ties the project to the OpenAI ecosystem. Worth knowing before building something larger.
- **Tracing is essential for multi-agent systems.** When a run misbehaved, the trace viewer showed exactly which agent did what, which was much faster than scattering print statements everywhere.

## A note on cost

The OpenAI `WebSearchTool` charges per call, so expect a small cost per run at the default of five searches per query. You can lower `HOW_MANY_SEARCHES` in `planner_agent.py`, and `search_context_size="low"` is already set to keep costs down.

## Model

Every agent uses `gpt-4o-mini` by default. If you have access to a different model, change the `model=` line in each of the four agent files.

## Acknowledgements

The design of this project follows the deep research pattern taught in Ed Donner's Agentic AI Engineering course. I rebuilt it as a standalone project to learn how each component fits together.

## License

Released under the MIT License. See [LICENSE](LICENSE) for details.
