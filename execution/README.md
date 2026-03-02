# execution/

This directory contains deterministic scripts and actions used by the agent.

## Purpose
- Store all repeatable, testable execution scripts here.
- Scripts should be self-contained and produce consistent outputs.
- Prefer Python or shell scripts for automation tasks.

## Conventions
- Name scripts descriptively: `scrape_news.py`, `parse_articles.py`, etc.
- Each script should include a usage comment at the top.
- Inputs should come from environment variables (via `.env`) or explicit CLI arguments.
