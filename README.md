# seo-pulse

Astro (static) + FastAPI + PostgreSQL behind Caddy, deployed with Docker Compose and GitHub Actions.
Optional n8n workflow asks an LLM (any OpenAI-compatible endpoint, e.g. Claude through a gateway) for a daily summary of GA4/GSC numbers.

Demo (Oracle Cloud VPS, Ubuntu 24.04, temporary): http://168.110.194.124

```
cp .env.example .env     # set secrets; local: HTTP_PORT=8080
docker compose up -d --build
curl localhost:8080/api/health
```

- `api/`: FastAPI, SQLAlchemy 2, Alembic (runs on container start), pytest, ruff
- `web/`: Astro + TypeScript, served by Caddy; `/api/*` is reverse-proxied to the API
- `n8n/daily-summary.json`: import into n8n (`docker compose --profile automation up -d n8n`)
- `.github/workflows/ci.yml`: ruff + pytest + astro check/build, then SSH deploy to the VPS on main

Write endpoints need header `x-api-token`. Set a real domain in `SITE_ADDRESS` for automatic HTTPS (Cloudflare DNS to the VPS).
