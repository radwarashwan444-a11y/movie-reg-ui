# Agenda Debate Arena

A Gradio app where two **different free LLMs from two different providers** debate a country's politics:

- 🏛️ **Government**: Google Gemini (free tier)
- 🗳️ **Opposition**: Llama via Groq (free tier)

## Features
- Country is entered in the UI; both system prompts are built from it.
- **Agenda-driven rounds**: each round has its own topic (economy, healthcare, education...). You can also write a custom agenda.
- Two debate styles: formal parliament or TV talk show.
- Both sides must cite real data and statistics with source and year, and must never invent numbers.
- **Maximum 10 rounds** (hard-capped in code and in the UI slider).
- Download the full debate as a Markdown file.

## Project structure
| File | Purpose |
|---|---|
| `app.py` | Gradio UI and debate loop |
| `debaters.py` | `Debater` class wrapping each LLM provider |
| `prompts.py` | System prompts, styles, default agenda, round limit |

## Run
```bash
pip install -r requirements.txt
cp .env.example .env   # add your free Gemini and Groq keys
python app.py
```
API keys live only in `.env` (git-ignored) or the password fields. Nothing secret is committed.

## Disclaimer
LLMs can misremember statistics. Verify figures against the cited sources.
