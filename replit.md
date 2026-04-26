# Workspace

## Overview

pnpm workspace monorepo using TypeScript, plus a standalone Python/Streamlit app.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Key Commands

- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- `pnpm --filter @workspace/api-server run dev` — run API server locally

See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details.

---

## Scaler Sales Agent

Python + Streamlit app for Scaler's BDA (Business Development Associate) sales team.

**Location:** `artifacts/scaler-sales-agent/`
**Port:** 22186
**Start command:** `bash /home/runner/workspace/artifacts/scaler-sales-agent/start.sh`

### Features

1. **Pre-Sales BDA Nudge** — Enter lead profile → Claude (via Replit AI proxy) generates a WhatsApp-style prep brief → auto-sent to the BDA via Twilio WhatsApp.
2. **Post-Call Personalised PDF** — Paste transcript or upload audio (Whisper tiny) → Claude generates structured JSON → WeasyPrint renders a branded PDF → BDA approves → sent to lead via Twilio WhatsApp.

### PDF Archetypes

Three visually distinct PDF layouts based on Claude's lead classification:
- `career_switcher` — ROI-first, career transition framing
- `senior_explorer` — Peer quality and applied learning emphasis
- `fresh_graduate` — Safety net, financing, parent-friendly messaging

### File Structure

```
artifacts/scaler-sales-agent/
├── app.py                        # Main Streamlit app
├── requirements.txt              # Python dependencies
├── start.sh                      # Startup script
├── .streamlit/config.toml        # Streamlit config
├── static/pdfs/                  # Generated PDFs (served publicly)
└── utils/
    ├── claude_client.py          # Anthropic API via Replit proxy
    ├── pdf_generator.py          # WeasyPrint HTML→PDF with 3 archetypes
    ├── whatsapp_sender.py        # Twilio WhatsApp (text + PDF)
    ├── scaler_scraper.py         # Scrapes scaler.com for curriculum grounding
    └── audio_transcriber.py      # OpenAI Whisper tiny for audio→transcript
```

### Environment Variables / Secrets Required

| Key | Purpose |
|-----|---------|
| `AI_INTEGRATIONS_ANTHROPIC_BASE_URL` | Replit proxy base URL for Claude |
| `AI_INTEGRATIONS_ANTHROPIC_API_KEY` | Replit proxy API key |
| `TWILIO_ACCOUNT_SID` | Twilio account identifier |
| `TWILIO_AUTH_TOKEN` | Twilio auth token |
| `TWILIO_WHATSAPP_NUMBER` | Twilio WhatsApp sender number (E.164 format) |

### Python Dependencies

Core: `streamlit`, `anthropic`, `twilio`, `weasyprint`, `beautifulsoup4`, `requests`, `jinja2`, `Pillow`
System (Nix): `cairo`, `pango`, `glib`, `fontconfig`, `harfbuzz`, `gdk-pixbuf`
Optional: `openai-whisper` (installed at startup; enables audio transcription)
