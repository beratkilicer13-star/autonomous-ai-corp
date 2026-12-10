# AUTONOMOUS AI CORP

A zero-budget learning prototype for an AI-assisted digital business planner.

## Current capabilities

- CEO-style company status report
- Rule-based task prioritization
- Optional OpenAI-compatible chat model connector
- Local task dashboard and local completion tracking
- Research, product, marketing, and budget-planning modules

## Run locally

Requires Python 3.10 or newer.

```bash
python main.py
```

No third-party Python packages are required for the starter version.

## Optional AI model

The app can call a chat-completions-compatible provider when configured. Set these
environment variables in your local environment:

- `AI_BASE_URL`
- `AI_MODEL`
- `AI_API_KEY` (only if your chosen provider requires one)

Do not commit real API keys, passwords, or tokens. The example file is
`.env.example`; it is documentation only and is not loaded automatically.

A provider may charge for usage. Do not add billing details or purchase credits
without an adult's help and explicit approval. The project is designed to remain
usable without connecting a paid model.

## Safety boundaries

This prototype only creates plans and tracks local task status. It does not
register businesses, open accounts, send messages, publish content, sign
contracts, make purchases, or move money. Those actions require informed human
review and approval. No income or profit is guaranteed.

## Important hosting note

This repository is source code, not a running 24/7 service. Free hosting and
notebook services may sleep, impose quotas, or stop workloads. Continuous hosting
cannot be promised at zero cost.
