import os
import uuid
import base64
from pathlib import Path

STATIC_DIR = Path(__file__).parent.parent / "static" / "pdfs"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

SCALER_LOGO_B64 = ""


def _get_archetype_styles(archetype: str, primary_accent: str) -> dict:
    """Return CSS variable overrides based on archetype."""
    base = {
        "accent": primary_accent or "#FF6600",
        "navy": "#1A1A2E",
        "light_bg": "#FFF8F5",
        "section_border": "#FF6600",
        "hero_bg": "linear-gradient(135deg, #1A1A2E 0%, #2D2D4E 100%)",
    }

    if archetype == "career_switcher":
        base["accent"] = "#E55A00"
        base["light_bg"] = "#FFF5EE"
        base["hero_bg"] = "linear-gradient(135deg, #1A1A2E 0%, #3D1A00 100%)"
    elif archetype == "senior_explorer":
        base["accent"] = "#CC4400"
        base["light_bg"] = "#F5F0FF"
        base["section_border"] = "#CC4400"
        base["hero_bg"] = "linear-gradient(135deg, #1A1A2E 0%, #1A0D33 100%)"
    elif archetype == "fresh_graduate":
        base["accent"] = "#FF6600"
        base["light_bg"] = "#F0FFF4"
        base["section_border"] = "#00AA55"
        base["hero_bg"] = "linear-gradient(135deg, #00AA55 0%, #1A1A2E 100%)"

    return base


def _render_sections(sections: list, styles: dict, archetype: str) -> str:
    html_parts = []
    for section in sorted(sections, key=lambda s: s.get("priority", 99)):
        title = section.get("title", "")
        content = section.get("content", "")
        content_html = content.replace("\n", "<br/>")
        html_parts.append(f"""
        <div class="section">
            <h2 class="section-title">{title}</h2>
            <div class="section-content">{content_html}</div>
        </div>""")
    return "\n".join(html_parts)


def _render_qa_block(questions: list, styles: dict) -> str:
    if not questions:
        return ""
    items = []
    for qa in questions:
        q = qa.get("question", "")
        a = qa.get("answer", "")
        items.append(f"""
        <div class="qa-item">
            <div class="qa-question">❓ {q}</div>
            <div class="qa-answer">{a}</div>
        </div>""")
    return f"""
    <div class="section qa-section">
        <h2 class="section-title">Your Questions — Answered</h2>
        {"".join(items)}
    </div>"""


def _render_special_block(block: dict, icon: str, styles: dict) -> str:
    if not block.get("visible"):
        return ""
    headline = block.get("headline", "")
    content = block.get("content", "").replace("\n", "<br/>")
    return f"""
    <div class="section special-block">
        <h2 class="section-title">{icon} {headline}</h2>
        <div class="section-content">{content}</div>
    </div>"""


def _build_html(pdf_data: dict, lead_name: str) -> str:
    archetype = pdf_data.get("archetype", "generic")
    styles = _get_archetype_styles(archetype, pdf_data.get("primary_accent", "#FF6600"))

    hero_headline = pdf_data.get("hero_headline", f"A Path Built for {lead_name}")
    hero_subline = pdf_data.get("hero_subline", "")
    closing_cta = pdf_data.get("closing_cta", "Take the Scaler entrance test — it's free and takes 30 minutes.")

    is_career_switcher = archetype == "career_switcher"
    is_senior = archetype == "senior_explorer"
    is_fresh = archetype == "fresh_graduate"

    sections_html = _render_sections(pdf_data.get("sections", []), styles, archetype)
    qa_html = _render_qa_block(pdf_data.get("questions_extracted", []), styles)
    roi_html = _render_special_block(pdf_data.get("roi_block", {}), "📊", styles)
    safety_html = _render_special_block(pdf_data.get("safety_block", {}), "🛡️", styles)
    peer_html = _render_special_block(pdf_data.get("peer_quality_block", {}), "🏆", styles)

    if is_career_switcher:
        body_order = roi_html + sections_html + qa_html + peer_html + safety_html
        header_tag = "CAREER TRANSITION GUIDE"
    elif is_senior:
        body_order = peer_html + sections_html + qa_html + roi_html + safety_html
        header_tag = "APPLIED LEARNING DEEP-DIVE"
    elif is_fresh:
        body_order = safety_html + sections_html + qa_html + roi_html + peer_html
        header_tag = "YOUR LAUNCHPAD GUIDE"
    else:
        body_order = qa_html + sections_html + roi_html + safety_html + peer_html
        header_tag = "PERSONALISED FOLLOW-UP"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif;
    color: #222;
    background: #fff;
    font-size: 13px;
    line-height: 1.6;
  }}

  .hero {{
    background: {styles['hero_bg']};
    color: #fff;
    padding: 48px 40px 36px;
    position: relative;
    overflow: hidden;
  }}
  .hero::after {{
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: {styles['accent']};
    opacity: 0.15;
    border-radius: 50%;
  }}
  .hero-tag {{
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 3px;
    color: {styles['accent']};
    text-transform: uppercase;
    margin-bottom: 16px;
  }}
  .hero-headline {{
    font-size: 26px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 12px;
    max-width: 80%;
  }}
  .hero-subline {{
    font-size: 13px;
    color: rgba(255,255,255,0.75);
    max-width: 70%;
    line-height: 1.5;
  }}
  .hero-name-badge {{
    margin-top: 20px;
    display: inline-block;
    background: {styles['accent']};
    color: #fff;
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
  }}

  .main-content {{
    padding: 32px 40px;
  }}

  .section {{
    margin-bottom: 28px;
    padding-bottom: 24px;
    border-bottom: 1px solid #F0F0F0;
  }}
  .section:last-child {{ border-bottom: none; }}

  .section-title {{
    font-size: 14px;
    font-weight: 700;
    color: {styles['navy']};
    margin-bottom: 10px;
    padding-left: 12px;
    border-left: 3px solid {styles['section_border']};
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}

  .section-content {{
    color: #444;
    line-height: 1.7;
    padding-left: 16px;
  }}

  .qa-section {{ background: {styles['light_bg']}; padding: 20px; border-radius: 8px; margin-bottom: 28px; }}
  .qa-item {{ margin-bottom: 18px; }}
  .qa-question {{
    font-weight: 600;
    color: {styles['navy']};
    margin-bottom: 6px;
    font-size: 12px;
  }}
  .qa-answer {{
    color: #333;
    padding-left: 20px;
    border-left: 2px solid {styles['accent']};
    line-height: 1.6;
  }}

  .special-block {{
    background: {styles['light_bg']};
    border-radius: 8px;
    padding: 20px;
    border-left: 4px solid {styles['accent']};
  }}

  .cta-block {{
    background: {styles['navy']};
    color: #fff;
    padding: 28px 40px;
    text-align: center;
    margin-top: 8px;
  }}
  .cta-headline {{
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 10px;
  }}
  .cta-text {{
    font-size: 12px;
    color: rgba(255,255,255,0.8);
    margin-bottom: 16px;
  }}
  .cta-button {{
    display: inline-block;
    background: {styles['accent']};
    color: #fff;
    padding: 12px 32px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.5px;
  }}

  .footer {{
    background: #F5F5F5;
    padding: 16px 40px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 10px;
    color: #888;
  }}
  .footer-brand {{
    font-weight: 700;
    color: {styles['accent']};
    font-size: 13px;
  }}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-tag">SCALER · {header_tag}</div>
  <div class="hero-headline">{hero_headline}</div>
  <div class="hero-subline">{hero_subline}</div>
  <div class="hero-name-badge">Prepared for {lead_name}</div>
</div>

<div class="main-content">
  {body_order}
</div>

<div class="cta-block">
  <div class="cta-headline">Your Next Step</div>
  <div class="cta-text">{closing_cta}</div>
  <div class="cta-button">Take the Free Entrance Test →</div>
</div>

<div class="footer">
  <div class="footer-brand">Scaler</div>
  <div>This document was prepared exclusively for {lead_name} · scaler.com</div>
</div>

</body>
</html>"""
    return html


def generate_pdf(pdf_data: dict, lead_name: str) -> tuple[bytes, str, str]:
    """
    Generate a PDF from the Claude-generated data.
    Returns (pdf_bytes, filename, html_content).
    """
    html = _build_html(pdf_data, lead_name)
    filename = f"scaler_{lead_name.lower().replace(' ', '_')}_{uuid.uuid4().hex[:8]}.pdf"
    filepath = STATIC_DIR / filename

    try:
        from weasyprint import HTML as WP_HTML
        pdf_bytes = WP_HTML(string=html).write_pdf()
    except Exception as e:
        try:
            import pdfkit
            pdf_bytes = pdfkit.from_string(html, False)
        except Exception:
            raise RuntimeError(
                f"PDF generation failed. WeasyPrint error: {e}. "
                "Ensure WeasyPrint system dependencies (Cairo, Pango) are installed."
            )

    with open(filepath, "wb") as f:
        f.write(pdf_bytes)

    return pdf_bytes, filename, html
