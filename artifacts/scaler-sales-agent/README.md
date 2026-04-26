# Scaler Sales Agent

## 1. What you built

A full-stack sales enablement tool for Scaler's BDA team with two flows. Before a call, the BDA enters the lead's profile and LinkedIn background — the agent scrapes current Scaler program details, runs them through Claude, and sends a WhatsApp nudge to the BDA's phone with a persona read, 2–3 resonance angles, likely objections, and a suggested opening hook. After the call, the BDA uploads the recording (Whisper transcribes it) or pastes the transcript — Claude classifies the lead as a career switcher, senior explorer, or fresh graduate, generates a fully branded PDF personalised to that archetype, the BDA reviews and approves it, and it's sent to the lead's WhatsApp as an attachment. A third tab lets BDAs generate and compare all three persona PDFs side by side to pick the best framing before sending.

---

## 2. One failure

**Input:** transcript under 5 lines — lead said very little on the call.

Claude fails to extract real questions and fills the PDF with generic Scaler marketing copy instead. The document looks polished but reads like a brochure. The personalisation only works when there's something specific in the transcript to personalise against.

---

## 3. Scale plan

The first thing to break is Whisper running synchronously inside the Streamlit process. At 100k leads a month, even 10 concurrent BDA sessions uploading audio will block each other — Whisper on CPU takes 30–60 seconds per file and Streamlit's threading model isn't built for this. Move transcription to an async job queue or a managed API. The second constraint is PDF storage: files are written to the local container filesystem, which is wiped on every redeploy. Those move to object storage before any team-wide rollout. WeasyPrint PDF generation is also CPU-heavy and blocking — at real scale it joins the same job queue.
