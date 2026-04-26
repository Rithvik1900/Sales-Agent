import requests
from bs4 import BeautifulSoup
import streamlit as st
import re

SCALER_FACTS_FALLBACK = """
SCALER PROGRAMS — VERIFIED FACTS:

1. Scaler Academy (Flagship):
   - Duration: 12 months
   - Target: Software engineers, 0–7 years of experience
   - Focus: Data structures, algorithms, system design, full-stack, AI/ML
   - Fee: ~₹3.5 Lakhs (financing and EMI options available)
   - Format: Live classes, mentor sessions, peer coding, mock interviews

2. Scaler Data Science & ML:
   - Duration: 12+ months
   - Focus: ML, deep learning, NLP, MLOps, real-world projects

3. Scaler DevOps & Cloud Engineering:
   - Duration: 9 months
   - Focus: AWS/GCP/Azure, CI/CD, Kubernetes, infrastructure

GENERAL FACTS:
- Strong alumni placement at product companies (Google, Amazon, Flipkart, etc.)
- EMI and financing options available — specific approved amounts not confirmed here
- Admission via entrance test (Scaler Hiring Test)
- Mentors from top product companies
- Project-based learning with real-world codebases

ANTI-HALLUCINATION RULE:
If asked for specific salary figures, alumni statistics, exact placement percentages,
or detailed curriculum modules not listed above — say "I will confirm this detail
and follow up with you personally." Never fabricate specific numbers or claims.
"""

SCALER_PAGES = [
    "https://www.scaler.com/academy/",
    "https://www.scaler.com/data-science-and-machine-learning/",
    "https://www.scaler.com/devops-and-cloud-engineering/",
]

_cached_knowledge = None


def _clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def _scrape_page(url: str, timeout: int = 10) -> str:
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "meta", "link"]):
            tag.decompose()

        selectors = [
            "main", "article", ".content", "#content",
            ".program-details", ".curriculum", ".features",
            "h1", "h2", "h3", "p", "li"
        ]

        texts = []
        seen = set()
        for selector in selectors:
            for el in soup.select(selector):
                t = el.get_text(separator=" ").strip()
                if t and t not in seen and len(t) > 20:
                    seen.add(t)
                    texts.append(t)

        combined = "\n".join(texts[:80])
        return _clean_text(combined)[:3000]
    except Exception as e:
        return f"[Could not scrape {url}: {e}]"


def get_scaler_knowledge() -> str:
    global _cached_knowledge
    if _cached_knowledge is not None:
        return _cached_knowledge

    scraped_parts = []
    for url in SCALER_PAGES:
        content = _scrape_page(url)
        if content and not content.startswith("[Could not"):
            scraped_parts.append(f"--- From {url} ---\n{content}")

    if scraped_parts:
        scraped_section = "\n\n".join(scraped_parts)
        _cached_knowledge = (
            f"SCALER WEBSITE — SCRAPED CURRICULUM DATA (use for curriculum claims):\n\n"
            f"{scraped_section}\n\n"
            f"{'='*60}\n\n"
            f"{SCALER_FACTS_FALLBACK}"
        )
    else:
        _cached_knowledge = SCALER_FACTS_FALLBACK

    return _cached_knowledge


def get_scaler_knowledge_cached() -> str:
    """Streamlit-cached version."""
    return get_scaler_knowledge()
