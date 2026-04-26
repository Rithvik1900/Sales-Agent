# Scaler Sales Agent

## What you built

A Streamlit app that supercharges Scaler BDAs at two drop-off points: before the call and after it. Pre-call, it takes a lead's profile (name, company, years of experience, intent, LinkedIn background) and generates a short, scannable WhatsApp briefing for the BDA — persona, angles, objections, and an opening hook — sent automatically via Twilio. Post-call, it accepts either a text transcript or a call recording (transcribed with OpenAI Whisper tiny model), extracts the lead's open questions, and generates a 2–3 page branded PDF that addresses each question using real curriculum data scraped from scaler.com. The PDF layout and framing differ by lead archetype (career switcher, senior explorer, fresh graduate) — not just the copy, but the section order, accent colour, and information hierarchy. Every lead-facing send goes through a BDA Approve / Edit / Skip gate before firing via Twilio WhatsApp.

## One failure I found

When the lead's transcript is very short (under 5 lines), Claude sometimes fails to extract meaningful questions and instead generates generic Scaler marketing copy as "answers." The PDF looks polished but reads like a brochure — the personalisation collapses. Root cause: the question-extraction prompt needs a minimum-content guard.

## Scale plan

At 100,000 leads per month, two things break first: (1) Whisper transcription — running the tiny model locally per request is ~15–30 seconds and single-threaded; at scale this needs a dedicated async transcription queue (AWS Transcribe or a Celery + GPU worker). (2) WeasyPrint PDF generation — it's CPU-heavy and blocking; Streamlit's single-process model means concurrent users queue up. Fix: move PDF generation to a background job queue with pre-signed S3 URLs for delivery, decoupled from the Streamlit session.
