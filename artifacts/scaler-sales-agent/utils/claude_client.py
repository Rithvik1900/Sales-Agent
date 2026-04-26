import os
import json
import anthropic
from typing import Any

_client = None


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        base_url = os.environ.get("AI_INTEGRATIONS_ANTHROPIC_BASE_URL")
        api_key = os.environ.get("AI_INTEGRATIONS_ANTHROPIC_API_KEY", "placeholder")
        kwargs: dict[str, Any] = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        _client = anthropic.Anthropic(**kwargs)
    return _client


def generate_bda_nudge(
    lead_name: str,
    current_company: str,
    years_exp: int,
    intent_goal: str,
    linkedin_background: str,
    scaler_knowledge: str,
) -> str:
    client = get_client()
    system_prompt = f"""You are a sharp, friendly Scaler sales team member sending a quick WhatsApp message to a BDA
colleague to help them prepare for an upcoming call with a lead. Write like a teammate, not a
corporate document. Short, scannable, no bullet walls. Use plain English.

{scaler_knowledge}

RULES:
- Mark anything inferred with "(inferred)" — be honest about what you know vs. what you're guessing
- Never fabricate Scaler curriculum details. If unsure, say "I'll confirm and get back"
- Keep the ENTIRE message under 1200 characters (not words — characters). The BDA is reading on their phone 2 minutes before dialling. Be ruthlessly concise.
- No generic advice. Everything must be tied to something specific about THIS lead
"""

    user_prompt = f"""Prepare me for my call with this lead:

Name: {lead_name}
Current Company: {current_company}
Years of Experience: {years_exp}
Intent/Goal: {intent_goal}
LinkedIn Background: {linkedin_background}

Give me exactly this structure (no headers, just flowing WhatsApp text with line breaks):

1. Who they are (2 plain lines — facts only, no fluff)
2. Their likely persona and why you think so (be honest about inferences)
3. 2–3 angles that'll resonate with THIS person specifically (tied to something real about them)
4. 2–3 objections to expect + one-line handle for each
5. A suggested opening hook for the call (something that shows I know who they are)

Write it like you're texting me from the next desk. Not a brief. Not an email."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text


def generate_pdf_content(
    lead_name: str,
    current_company: str,
    years_exp: int,
    intent_goal: str,
    linkedin_background: str,
    transcript: str,
    scaler_knowledge: str,
) -> dict:
    client = get_client()

    system_prompt = f"""You are an expert sales enablement AI. Generate a personalised follow-up document
for a Scaler lead. Output ONLY valid JSON with no additional text.

{scaler_knowledge}

CRITICAL RULES:
1. Only use Scaler facts from the provided knowledge. If unsure about curriculum depth, module names,
   or specific statistics — write "I will confirm this detail and follow up with you personally."
2. Never invent salary figures, placement percentages, or curriculum modules not in the knowledge.
3. The content must be SPECIFIC to this lead — not generic Scaler marketing copy.
4. Determine the lead archetype and tailor layout accordingly."""

    user_prompt = f"""Lead Profile:
Name: {lead_name}
Company: {current_company}
Experience: {years_exp} years
Goal: {intent_goal}
Background: {linkedin_background}

Call Transcript:
{transcript}

Generate a JSON response with exactly these fields:

{{
  "archetype": "career_switcher" | "senior_explorer" | "fresh_graduate" | "generic",
  "archetype_reasoning": "one sentence explaining why",
  "hero_headline": "personalised headline for THIS lead (not generic — reference their situation)",
  "hero_subline": "one supporting sentence",
  "primary_accent": "#FF6600" | "#E55A00" | "#CC4400",
  "questions_extracted": [
    {{"question": "exact question from transcript", "answer": "specific answer using Scaler knowledge"}}
  ],
  "sections": [
    {{
      "title": "section title",
      "content": "paragraph or structured content",
      "priority": 1
    }}
  ],
  "roi_block": {{
    "visible": true | false,
    "headline": "ROI section headline",
    "content": "ROI reasoning specific to their profile"
  }},
  "safety_block": {{
    "visible": true | false,
    "headline": "Safety/financing section headline",
    "content": "Financing and risk reduction content"
  }},
  "peer_quality_block": {{
    "visible": true | false,
    "headline": "Cohort quality section headline",
    "content": "Peer quality and credibility content"
  }},
  "cover_message": "short personalised WhatsApp message the BDA sends to the lead alongside the PDF (under 80 words, warm but direct)",
  "closing_cta": "clear next step for the lead"
}}

Archetype guidance:
- career_switcher: ROI math is #1, career transition story, concrete before/after. Show sections: roi_block first, then questions.
- senior_explorer: Peer quality + applied vs academic depth is #1. Credibility, cohort, what papers can't teach.
- fresh_graduate: Safety net + financing is #1. Job guarantee framing, encouragement, parent-friendly messaging.
- generic: balanced structure, lead with questions_extracted.

The hero_headline MUST reference something specific about this lead (their company, goal, situation).
Sections order should differ by archetype — put the most relevant content first.
Generate at least 3 sections addressing their specific concerns from the transcript."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = message.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    if raw.endswith("```"):
        raw = raw[:-3].strip()

    return json.loads(raw)
