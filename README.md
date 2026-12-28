# AI Intelligence Hub

`feeds -> collect.py -> data/items.json -> index.html (GitHub Pages)`, scheduled by GitHub Actions every 6 hours (UTC).

## Run locally (Python 3.10+, no packages, no API keys)
    python -m unittest discover -s tests -t .
    python collect.py
    python -m http.server 8000

## Deploy
1. Create a GitHub repository and push these files to `main`.
2. Settings > Pages > Source: **GitHub Actions**.
3. Actions tab: run `update-and-deploy`, then open the Pages URL.

## Sources
Listed in `SOURCES` in collect.py. Anthropic is covered only through Claude Code releases.

## Limitations
- Relevance is keyword matching, not expert judgement. Summaries are feed excerpts.
- Items are kept 45 days. Read and saved marks stay in one browser.
- No benchmark tables, model specs, pricing, GitHub star tracking or written analysis yet.

## Roadmap
1. Hand-verified `models.json` with source and date per score, then comparison charts.
2. Repository stats from the GitHub API. 3. Optional LLM analysis (key in Actions secrets), evaluated against your own labels.
