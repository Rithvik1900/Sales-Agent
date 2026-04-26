import streamlit as st
import os
import base64
import json
from pathlib import Path

DEMO_PROFILES = {
    "career_switcher": {
        "name": "Rohan Sharma",
        "company": "TCS",
        "years_exp": 4,
        "intent": "Wants to transition to a product company, targeting AI/ML engineering roles at startups and mid-size tech companies",
        "linkedin": "B.Tech CSE from VIT 2019, SDE-2 at TCS for 4 years on banking core systems, no product company experience",
    },
    "senior_explorer": {
        "name": "Priya Mehta",
        "company": "Google",
        "years_exp": 7,
        "intent": "SDE-II at Google exploring structured learning in system design and ML to move to Staff Engineer track",
        "linkedin": "IIT Bombay CS 2016, 3 years at Flipkart, 4 years at Google on Search infrastructure",
    },
    "fresh_graduate": {
        "name": "Arjun Patel",
        "company": "LNCT Bhopal (final year)",
        "years_exp": 0,
        "intent": "Final year student wanting to break into FAANG or top product companies, currently no job offer",
        "linkedin": "B.Tech IT from LNCT Bhopal 2024, 2-month internship at a local startup, minimal DSA practice",
    },
}

DEMO_TRANSCRIPTS = {
    "career_switcher": (
        "BDA: Hey Rohan, thanks for picking up! I wanted to follow up on your interest in Scaler.\n"
        "Rohan: Yeah sure, I've been looking at it. I'm at TCS for 4 years now and feeling stuck. Same kind of work, not learning much.\n"
        "BDA: Totally get that. What kind of roles are you targeting?\n"
        "Rohan: I want to get into a product company. Maybe ML or data stuff. But is it too late at 4 years of experience?\n"
        "BDA: Not at all. What's your main concern?\n"
        "Rohan: Honestly? Money. I'm earning okay now. If I spend 6 months studying and it doesn't work out, that's a big risk. Also the fees — 3-4 lakhs is not small money.\n"
        "BDA: Understood. Have you started DSA practice?\n"
        "Rohan: I do LeetCode sometimes but not consistently. Maybe 50-60 problems. I need structure, that's the problem.\n"
        "BDA: What companies are you targeting?\n"
        "Rohan: Even a good Series B startup paying 25-30 LPA would be amazing. From TCS I'm at 12 LPA. The jump would be life-changing.\n"
        "Rohan: Do people actually get placed through Scaler or is it just marketing?"
    ),
    "senior_explorer": (
        "BDA: Hi Priya, hope I'm not catching you at a bad time!\n"
        "Priya: No it's fine, I have 15 minutes between meetings. You said this was about Scaler's advanced program?\n"
        "BDA: Yes exactly. Given your background at Google, what drew your interest?\n"
        "Priya: I'm a SDE-II and I want to move to the Staff track. My manager says I need more breadth — system design, ML systems, not just Search infra. I want something structured.\n"
        "BDA: What have you tried so far?\n"
        "Priya: I've read DDIA, done a few Coursera courses. But they're too theoretical. I want to work on actual hard problems with people at my level. The Coursera cohort was mostly juniors.\n"
        "BDA: So peer quality is important to you.\n"
        "Priya: Critical. I don't want to pay for something where I'm the most senior person in the room.\n"
        "BDA: What about time commitment?\n"
        "Priya: That's my other concern. If it's 20 hours a week I can't do it. What's the real time commitment?\n"
        "Priya: And honestly — is the credential or the actual learning more important to you?\n"
        "Priya: Learning, 100%. I don't need a certificate. Google doesn't care. I need to actually level up.\n"
        "Priya: What would make this a no-brainer? Concrete evidence that your alumni at Staff/L6 level exist and got there through Scaler. Real names or companies, not marketing fluff."
    ),
    "fresh_graduate": (
        "BDA: Hi Arjun! Thanks for connecting. Final year at LNCT?\n"
        "Arjun: Yes bhaiya, final year only. Placements were not great this year at our college. Most offers were 3.5 to 4 LPA service companies.\n"
        "BDA: What kind of job are you targeting?\n"
        "Arjun: I want to get into a product company. At least 8-10 LPA. But honestly I don't know if that's realistic from my college. My DSA is weak.\n"
        "BDA: How much time do you have?\n"
        "Arjun: I graduate in May. I have about 6 months. But bhaiya, fees is a big problem. My parents are worried. They think I should just take the 4 LPA offer. My father works in a bank. 3-4 lakh is a lot for our family.\n"
        "BDA: That's a real concern. Has your family heard of income share or loan options?\n"
        "Arjun: No, they don't know about this. My father will want to know — what if I don't get a job? Then we paid 3 lakh for nothing. That's his worry.\n"
        "Arjun: Even Amazon or Flipkart would be amazing. My friend from IIT got into Flipkart at 18 LPA. I know I'm not from IIT but I want to try. Is it even possible?\n"
        "BDA: Absolutely possible. Are you willing to commit 6 months seriously?\n"
        "Arjun: Yes bhaiya, I'm ready to work hard. I just need structure and some reassurance for my parents."
    ),
}

PERSONA_CONFIG = {
    "career_switcher": {
        "label": "Career Switcher",
        "icon": "🚀",
        "color": "#E55A00",
        "bg": "#FFF5EE",
        "border": "#E55A00",
    },
    "senior_explorer": {
        "label": "Senior Explorer",
        "icon": "🔬",
        "color": "#7C3AED",
        "bg": "#F5F0FF",
        "border": "#7C3AED",
    },
    "fresh_graduate": {
        "label": "Fresh Graduate",
        "icon": "🌱",
        "color": "#00AA55",
        "bg": "#F0FFF4",
        "border": "#00AA55",
    },
}

st.set_page_config(
    page_title="Scaler Sales Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background: #FAFAFA; }
    .main-header {
        background: linear-gradient(135deg, #1A1A2E 0%, #2D2D4E 100%);
        color: white;
        padding: 24px 32px;
        border-radius: 12px;
        margin-bottom: 24px;
    }
    .main-header h1 { font-size: 28px; font-weight: 800; margin: 0; color: white; }
    .main-header p { color: rgba(255,255,255,0.7); margin: 4px 0 0; font-size: 14px; }
    .accent { color: #FF6600; }
    .card {
        background: white;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #F0F0F0;
        margin-bottom: 16px;
    }
    .success-card {
        background: #F0FFF4;
        border: 1px solid #00AA55;
        border-radius: 12px;
        padding: 20px;
    }
    .nudge-card {
        background: #FFF8F5;
        border: 1px solid #FF6600;
        border-radius: 12px;
        padding: 20px;
        white-space: pre-wrap;
        font-size: 14px;
        line-height: 1.7;
    }
    .onboarding-hero {
        background: linear-gradient(135deg, #FF6600 0%, #E55A00 100%);
        color: white;
        padding: 48px 40px;
        border-radius: 16px;
        text-align: center;
        margin-bottom: 32px;
    }
    .onboarding-hero h1 { font-size: 36px; font-weight: 800; margin-bottom: 8px; color: white; }
    .onboarding-hero p { font-size: 16px; color: rgba(255,255,255,0.85); max-width: 500px; margin: 0 auto; }
    .step-badge {
        display: inline-block;
        background: #FF6600;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    .transcript-box {
        background: #F5F5F5;
        border-radius: 8px;
        padding: 16px;
        font-size: 13px;
        line-height: 1.6;
        border-left: 3px solid #FF6600;
        margin-top: 8px;
    }
    .approve-btn { background: #00AA55 !important; color: white !important; }
    .skip-btn { background: #888 !important; color: white !important; }
    div[data-testid="stTabs"] [role="tab"] {
        font-weight: 600;
        font-size: 15px;
    }
    .info-row {
        display: flex; gap: 12px; margin-bottom: 12px;
    }
    .info-chip {
        background: #F0F0F0;
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 12px;
        color: #555;
    }
    .pdf-preview-frame {
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    defaults = {
        "bda_number": None,
        "lead_number": None,
        "onboarding_done": False,
        "nudge_result": None,
        "nudge_sent": False,
        "pdf_data": None,
        "pdf_bytes": None,
        "pdf_filename": None,
        "pdf_html": None,
        "cover_message": None,
        "cover_editing_mode": False,
        "pdf_approved": False,
        "pdf_skipped": False,
        "pdf_sent": False,
        "transcript_text": None,
        "scaler_knowledge": None,
        "compare_pdfs": {},
        "switch_to_approval": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def check_ai_integration():
    """Warn early if the Replit Anthropic AI integration env vars are absent."""
    base_url = os.environ.get("AI_INTEGRATIONS_ANTHROPIC_BASE_URL")
    api_key = os.environ.get("AI_INTEGRATIONS_ANTHROPIC_API_KEY")
    if not base_url and not api_key:
        st.warning(
            "⚠️ **Replit Anthropic integration not detected.** "
            "Add the Anthropic AI integration from the Replit integrations panel so the app can "
            "call Claude. The environment variables `AI_INTEGRATIONS_ANTHROPIC_BASE_URL` and "
            "`AI_INTEGRATIONS_ANTHROPIC_API_KEY` must be set.",
            icon="🤖",
        )


def get_scaler_knowledge():
    if not st.session_state.scaler_knowledge:
        with st.spinner("Loading Scaler program data from scaler.com..."):
            from utils.scaler_scraper import get_scaler_knowledge as _get
            st.session_state.scaler_knowledge = _get()
    return st.session_state.scaler_knowledge


def preload_scaler_knowledge():
    """Eagerly load Scaler curriculum data at app startup."""
    if not st.session_state.scaler_knowledge:
        with st.spinner("Fetching Scaler curriculum data at startup..."):
            from utils.scaler_scraper import get_scaler_knowledge as _get
            st.session_state.scaler_knowledge = _get()


def show_onboarding():
    st.markdown("""
    <div class="onboarding-hero">
        <h1>🎯 Scaler Sales Agent</h1>
        <p>AI-powered prep for BDAs — personalised nudges before the call, branded PDFs after it.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Setup — Enter WhatsApp Numbers")
        st.markdown("These numbers will receive the WhatsApp messages from the agent.")

        st.markdown("📱 **Your WhatsApp Number (BDA)**")
        bda_col_prefix, bda_col_input = st.columns([1, 4])
        with bda_col_prefix:
            st.text_input("bda_prefix", value="+91", disabled=True, label_visibility="collapsed")
        with bda_col_input:
            bda_digits = st.text_input("bda_digits", placeholder="9876543210", max_chars=10, label_visibility="collapsed")

        st.markdown("📱 **Lead's WhatsApp Number**")
        lead_col_prefix, lead_col_input = st.columns([1, 4])
        with lead_col_prefix:
            st.text_input("lead_prefix", value="+91", disabled=True, label_visibility="collapsed")
        with lead_col_input:
            lead_digits = st.text_input("lead_digits", placeholder="9876543210", max_chars=10, label_visibility="collapsed")

        if st.button("Start →", type="primary", use_container_width=True):
            bda_clean = bda_digits.strip().replace(" ", "")
            lead_clean = lead_digits.strip().replace(" ", "")
            if not bda_clean or not lead_clean:
                st.error("Both numbers are required to proceed.")
            elif not bda_clean.isdigit() or len(bda_clean) != 10:
                st.error("Your number must be exactly 10 digits (e.g. 9876543210)")
            elif not lead_clean.isdigit() or len(lead_clean) != 10:
                st.error("Lead number must be exactly 10 digits (e.g. 9876543210)")
            else:
                st.session_state.bda_number = f"+91{bda_clean}"
                st.session_state.lead_number = f"+91{lead_clean}"
                st.session_state.onboarding_done = True
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


def lead_profile_form(prefix: str) -> dict | None:
    with st.expander("📋 Lead Profile", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Lead Name *", key=f"{prefix}_name", placeholder="Rohan Sharma")
            company = st.text_input("Current Company *", key=f"{prefix}_company", placeholder="TCS")
            years_exp = st.number_input("Years of Experience *", key=f"{prefix}_yoe", min_value=0, max_value=30, value=3)
        with col2:
            intent = st.text_area(
                "Intent / Goal *",
                key=f"{prefix}_intent",
                placeholder="Want to switch to a product company, interested in AI engineering roles",
                height=80,
            )
            linkedin = st.text_area(
                "LinkedIn / Background",
                key=f"{prefix}_linkedin",
                placeholder="B.Tech CSE VIT 2020, SDE-2 at TCS for 4 years, banking clients",
                height=80,
            )

    if not name or not company or not intent:
        return None

    return {
        "name": name.strip(),
        "company": company.strip(),
        "years_exp": int(years_exp),
        "intent": intent.strip(),
        "linkedin": linkedin.strip(),
    }


def show_pre_sales_tab():
    st.markdown("""
    <div class="card">
        <span class="step-badge">FEATURE 1</span>
        <h2 style="margin: 8px 0 4px; color: #1A1A2E;">Pre-Sales BDA Nudge</h2>
        <p style="color: #666; font-size: 14px;">
            Enter the lead's profile. The agent will generate a short, scannable WhatsApp prep message
            and send it straight to your number — no approval needed.
        </p>
    </div>
    """, unsafe_allow_html=True)

    profile = lead_profile_form("nudge")

    st.markdown("<br/>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button(
            "⚡ Generate & Send Nudge to BDA",
            type="primary",
            use_container_width=True,
            disabled=(profile is None),
        )

    if profile is None and not st.session_state.nudge_result:
        st.info("Fill in all required fields (marked *) to generate a nudge.")

    if generate_btn and profile:
        st.session_state.nudge_result = None
        st.session_state.nudge_sent = False

        knowledge = get_scaler_knowledge()

        with st.spinner("Generating personalised nudge via Claude..."):
            from utils.claude_client import generate_bda_nudge
            nudge = generate_bda_nudge(
                lead_name=profile["name"],
                current_company=profile["company"],
                years_exp=profile["years_exp"],
                intent_goal=profile["intent"],
                linkedin_background=profile["linkedin"],
                scaler_knowledge=knowledge,
            )
            st.session_state.nudge_result = nudge

        with st.spinner(f"Sending to BDA WhatsApp ({st.session_state.bda_number})..."):
            from utils.whatsapp_sender import send_whatsapp_message
            result = send_whatsapp_message(
                to_number=st.session_state.bda_number,
                message=f"🎯 Scaler Sales Agent — Lead Prep for {profile['name']}\n\n{nudge}",
            )
            st.session_state.nudge_sent = result.get("success", False)
            st.session_state.nudge_send_result = result

    if st.session_state.nudge_result:
        st.markdown("---")
        st.markdown("### Generated Nudge")
        st.markdown(f'<div class="nudge-card">{st.session_state.nudge_result}</div>', unsafe_allow_html=True)

        send_result = getattr(st.session_state, "nudge_send_result", {})
        if st.session_state.nudge_sent:
            st.success(f"✅ Nudge sent to BDA ({st.session_state.bda_number}) via WhatsApp!")
        else:
            err = send_result.get("error", "Unknown error")
            st.warning(f"⚠️ WhatsApp delivery failed: {err}")
            st.info("Copy the message above and send it manually, or check your Twilio credentials in Secrets.")


def show_post_call_tab():
    st.markdown("""
    <div class="card">
        <span class="step-badge">FEATURE 2</span>
        <h2 style="margin: 8px 0 4px; color: #1A1A2E;">Post-Call Personalised PDF</h2>
        <p style="color: #666; font-size: 14px;">
            Enter the lead's profile and provide a call transcript or upload the audio recording.
            The agent will generate a branded, personalised PDF and route it through BDA approval
            before sending to the lead's WhatsApp.
        </p>
    </div>
    """, unsafe_allow_html=True)

    profile = lead_profile_form("pdf")

    st.markdown("#### 📝 Call Input")
    input_mode = st.radio(
        "Input mode",
        ["Text Transcript", "Audio File Upload"],
        horizontal=True,
        key="pdf_input_mode",
    )

    transcript = None

    if input_mode == "Text Transcript":
        transcript_input = st.text_area(
            "Paste the call transcript here *",
            height=200,
            placeholder="BDA: Hey Rohan, thanks for picking up...\nRohan: Sure, I've been looking at Scaler...",
            key="pdf_transcript_text",
        )
        if transcript_input:
            transcript = transcript_input.strip()

    else:
        audio_file = st.file_uploader(
            "Upload call recording (.mp3 or .wav) *",
            type=["mp3", "wav"],
            key="pdf_audio_file",
        )
        if audio_file:
            if "audio_filename" not in st.session_state or st.session_state.audio_filename != audio_file.name:
                with st.spinner(f"Transcribing {audio_file.name} with Whisper (tiny model)..."):
                    try:
                        from utils.audio_transcriber import transcribe_audio
                        audio_bytes = audio_file.read()
                        transcript = transcribe_audio(audio_bytes, audio_file.name)
                        st.session_state.transcript_text = transcript
                        st.session_state.audio_filename = audio_file.name
                        st.success("✅ Audio transcribed successfully!")
                    except ImportError:
                        st.error("Whisper is not available. Install openai-whisper and torch.")
                        transcript = None
                    except Exception as e:
                        st.error(f"Transcription error: {e}")
                        transcript = None
            else:
                transcript = st.session_state.transcript_text

            if transcript:
                with st.expander("View transcript"):
                    st.markdown(f'<div class="transcript-box">{transcript}</div>', unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    ready = bool(profile and transcript and not st.session_state.pdf_approved and not st.session_state.pdf_skipped)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_pdf_btn = st.button(
            "📄 Generate Personalised PDF",
            type="primary",
            use_container_width=True,
            disabled=(not ready),
        )

    if not profile or not transcript:
        if not st.session_state.pdf_data:
            st.info("Fill in the lead profile and provide a transcript or audio file.")

    if generate_pdf_btn and profile and transcript:
        st.session_state.pdf_data = None
        st.session_state.pdf_bytes = None
        st.session_state.pdf_filename = None
        st.session_state.pdf_html = None
        st.session_state.cover_message = None
        st.session_state.pdf_approved = False
        st.session_state.pdf_skipped = False
        st.session_state.pdf_sent = False

        knowledge = get_scaler_knowledge()

        with st.spinner("Claude is extracting questions and crafting your personalised PDF..."):
            from utils.claude_client import generate_pdf_content
            pdf_data = generate_pdf_content(
                lead_name=profile["name"],
                current_company=profile["company"],
                years_exp=profile["years_exp"],
                intent_goal=profile["intent"],
                linkedin_background=profile["linkedin"],
                transcript=transcript,
                scaler_knowledge=knowledge,
            )
            st.session_state.pdf_data = pdf_data
            st.session_state.cover_message = pdf_data.get("cover_message", "")

        with st.spinner("Generating branded PDF with WeasyPrint..."):
            from utils.pdf_generator import generate_pdf
            pdf_bytes, pdf_filename, pdf_html = generate_pdf(pdf_data, profile["name"])
            st.session_state.pdf_bytes = pdf_bytes
            st.session_state.pdf_filename = pdf_filename
            st.session_state.pdf_html = pdf_html

        st.rerun()

    if st.session_state.pdf_data and st.session_state.pdf_bytes:
        show_pdf_approval_gate()


def show_pdf_approval_gate():
    pdf_data = st.session_state.pdf_data
    pdf_bytes = st.session_state.pdf_bytes
    pdf_filename = st.session_state.pdf_filename
    pdf_html = st.session_state.pdf_html
    cover_message = st.session_state.cover_message

    archetype = pdf_data.get("archetype", "generic")
    archetype_labels = {
        "career_switcher": "🚀 Career Switcher",
        "senior_explorer": "🔬 Senior Explorer",
        "fresh_graduate": "🌱 Fresh Graduate",
        "generic": "📋 Generic",
    }

    st.markdown("---")
    st.markdown("### 📄 PDF Preview & Approval Gate")

    col_meta, col_preview = st.columns([1, 2])

    with col_meta:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown(f"**Archetype:** {archetype_labels.get(archetype, archetype)}")
        st.markdown(f"**Reasoning:** {pdf_data.get('archetype_reasoning', '')}")
        st.markdown(f"**Hero Headline:** {pdf_data.get('hero_headline', '')}")

        q_count = len(pdf_data.get("questions_extracted", []))
        st.markdown(f"**Questions Extracted:** {q_count}")

        st.markdown("---")
        st.markdown("**Extracted Lead Questions:**")
        for qa in pdf_data.get("questions_extracted", []):
            with st.expander(f"❓ {qa.get('question', '')[:60]}..."):
                st.write(qa.get("answer", ""))

        st.markdown("</div>", unsafe_allow_html=True)

    with col_preview:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("**PDF Preview (HTML render):**")

        pdf_b64 = base64.b64encode(pdf_bytes).decode()
        st.download_button(
            "⬇️ Download PDF",
            data=pdf_bytes,
            file_name=pdf_filename,
            mime="application/pdf",
            use_container_width=True,
        )

        st.components.v1.html(pdf_html, height=500, scrolling=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💬 Cover Message for Lead")
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("*This message will be sent to the lead alongside the PDF.*")

    if not st.session_state.pdf_approved and not st.session_state.pdf_skipped:
        if st.session_state.cover_editing_mode:
            edited_cover = st.text_area(
                "Edit cover message:",
                value=st.session_state.cover_message,
                height=120,
                key="cover_msg_edit",
            )
            col_save, col_cancel = st.columns([1, 1])
            with col_save:
                if st.button("💾 Save Changes", use_container_width=True):
                    st.session_state.cover_message = edited_cover
                    st.session_state.cover_editing_mode = False
                    st.rerun()
            with col_cancel:
                if st.button("✗ Cancel", use_container_width=True):
                    st.session_state.cover_editing_mode = False
                    st.rerun()
        else:
            st.markdown(f'<div class="nudge-card" style="border-color:#888;">{st.session_state.cover_message}</div>', unsafe_allow_html=True)
            if st.button("✏️ Edit Message", use_container_width=True):
                st.session_state.cover_editing_mode = True
                st.rerun()
    else:
        st.markdown(f"> {st.session_state.cover_message}")
    st.markdown("</div>", unsafe_allow_html=True)

    def _reset_pdf():
        for k in ["pdf_data", "pdf_bytes", "pdf_filename", "pdf_html", "cover_message", "cover_editing_mode"]:
            st.session_state[k] = None
        for k in ["pdf_approved", "pdf_skipped", "pdf_sent"]:
            st.session_state[k] = False

    if not st.session_state.pdf_approved and not st.session_state.pdf_skipped and not st.session_state.cover_editing_mode:
        st.markdown("### ✅ Action")
        col_approve, col_skip = st.columns([2, 1])

        with col_approve:
            if st.button("✅ Approve & Send to Lead", type="primary", use_container_width=True):
                _send_pdf_to_lead()

        with col_skip:
            if st.button("⏭️ Skip — Don't Send", use_container_width=True):
                st.session_state.pdf_skipped = True
                st.rerun()

    elif st.session_state.pdf_approved:
        send_result = getattr(st.session_state, "pdf_send_result", {})
        method = send_result.get("method", "unknown")
        wame_link = send_result.get("wame_link")
        pdf_url = send_result.get("pdf_url") or getattr(st.session_state, "pdf_public_url", None)

        if st.session_state.pdf_sent or method in ("twilio_attachment", "twilio_link_fallback"):
            st.success(f"✅ PDF sent to lead ({st.session_state.lead_number}) via WhatsApp!")
            if method == "twilio_link_fallback":
                if pdf_url:
                    st.info(f"📎 PDF link included in message: {pdf_url}")
                if wame_link:
                    st.markdown("**Backup — open WhatsApp to share manually if needed:**")
                    st.markdown(f"**[📱 Open WhatsApp with pre-filled message]({wame_link})**")
                    st.code(wame_link, language=None)
        else:
            err = send_result.get("error", "Unknown error")
            st.warning(f"⚠️ Automatic WhatsApp delivery failed: {err}")
            st.markdown("**Fallback options — share manually:**")
            if wame_link:
                st.markdown(f"**[📱 Open WhatsApp to send manually]({wame_link})**")
                st.code(wame_link, language=None)
            if pdf_url:
                st.info(f"📎 PDF link to share: {pdf_url}")

        if st.button("🔄 Generate Another PDF", use_container_width=True):
            _reset_pdf()
            st.rerun()

    elif st.session_state.pdf_skipped:
        st.info("Skipped — nothing was sent to the lead. The PDF is still available for download above.")
        if st.button("🔄 Generate Another PDF", use_container_width=True):
            _reset_pdf()
            st.rerun()


def _send_pdf_to_lead():
    st.session_state.pdf_approved = True
    from utils.whatsapp_sender import send_whatsapp_pdf, get_public_pdf_url

    public_url = get_public_pdf_url(st.session_state.pdf_filename)
    st.session_state.pdf_public_url = public_url

    with st.spinner(f"Sending PDF to lead ({st.session_state.lead_number})..."):
        result = send_whatsapp_pdf(
            to_number=st.session_state.lead_number,
            cover_message=st.session_state.cover_message,
            pdf_bytes=st.session_state.pdf_bytes,
            filename=st.session_state.pdf_filename,
            public_pdf_url=public_url,
        )

    st.session_state.pdf_send_result = result
    method = result.get("method", "")
    twilio_sent = method in ("twilio_attachment", "twilio_link_fallback", "message_only")
    st.session_state.pdf_sent = result.get("success", False) and twilio_sent
    if not st.session_state.pdf_sent:
        st.session_state.pdf_send_error = result.get("error", "Unknown error")

    st.rerun()


def _generate_one_persona_pdf(persona_key: str, knowledge: str) -> dict:
    """Generate PDF data + bytes + html for a single persona using demo data."""
    from utils.claude_client import generate_pdf_content
    from utils.pdf_generator import generate_pdf

    profile = DEMO_PROFILES[persona_key]
    transcript = DEMO_TRANSCRIPTS[persona_key]

    pdf_data = generate_pdf_content(
        lead_name=profile["name"],
        current_company=profile["company"],
        years_exp=profile["years_exp"],
        intent_goal=profile["intent"],
        linkedin_background=profile["linkedin"],
        transcript=transcript,
        scaler_knowledge=knowledge,
    )
    pdf_bytes, pdf_filename, pdf_html = generate_pdf(pdf_data, profile["name"])
    cover_message = pdf_data.get("cover_message", "")
    return {
        "pdf_data": pdf_data,
        "pdf_bytes": pdf_bytes,
        "pdf_filename": pdf_filename,
        "pdf_html": pdf_html,
        "cover_message": cover_message,
    }


def show_compare_tab():
    st.markdown("""
    <div class="card">
        <span class="step-badge">FEATURE 3</span>
        <h2 style="margin: 8px 0 4px; color: #1A1A2E;">Side-by-Side Persona Comparison</h2>
        <p style="color: #666; font-size: 14px;">
            Generate all three persona PDFs simultaneously using pre-built demo profiles.
            Compare how personalisation differences — accent colours, hero headline, section order,
            and content framing — vary across archetypes. Then select one to push through the
            approval and WhatsApp send flow.
        </p>
    </div>
    """, unsafe_allow_html=True)

    compare_pdfs = st.session_state.compare_pdfs
    all_generated = all(k in compare_pdfs for k in PERSONA_CONFIG)

    col_btn, _, _ = st.columns([1, 1, 1])
    with col_btn:
        label = "🔄 Regenerate All 3 Persona PDFs" if all_generated else "✨ Generate All 3 Persona PDFs"
        generate_all = st.button(label, type="primary", use_container_width=True)

    if generate_all:
        import concurrent.futures

        st.session_state.compare_pdfs = {}
        knowledge = get_scaler_knowledge()

        persona_keys = list(PERSONA_CONFIG.keys())

        cols = st.columns(3)
        col_status = {}
        for i, persona_key in enumerate(persona_keys):
            cfg = PERSONA_CONFIG[persona_key]
            with cols[i]:
                col_status[persona_key] = st.empty()
                col_status[persona_key].info(
                    f"{cfg['icon']} **{cfg['label']}**\n\nGenerating PDF…"
                )

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_key = {
                executor.submit(_generate_one_persona_pdf, pk, knowledge): pk
                for pk in persona_keys
            }
            for future in concurrent.futures.as_completed(future_to_key):
                pk = future_to_key[future]
                cfg = PERSONA_CONFIG[pk]
                try:
                    st.session_state.compare_pdfs[pk] = future.result()
                    col_status[pk].success(
                        f"{cfg['icon']} **{cfg['label']}**\n\nPDF ready ✅"
                    )
                except Exception as e:
                    col_status[pk].error(
                        f"{cfg['icon']} **{cfg['label']}**\n\nFailed: {e}"
                    )

        st.rerun()

    if compare_pdfs:
        cols = st.columns(3)
        persona_keys = list(PERSONA_CONFIG.keys())

        for i, persona_key in enumerate(persona_keys):
            if persona_key not in compare_pdfs:
                continue

            cfg = PERSONA_CONFIG[persona_key]
            result = compare_pdfs[persona_key]
            pdf_data = result["pdf_data"]
            pdf_html = result["pdf_html"]
            pdf_bytes = result["pdf_bytes"]
            hero_headline = pdf_data.get("hero_headline", "")
            questions = pdf_data.get("questions_extracted", [])[:3]
            color = cfg["color"]
            bg = cfg["bg"]
            border = cfg["border"]

            with cols[i]:
                st.markdown(
                    f'<div style="background:{bg}; border:2px solid {border}; border-radius:10px; '
                    f'padding:10px 14px; margin-bottom:10px;">'
                    f'<span style="font-size:20px">{cfg["icon"]}</span> '
                    f'<strong style="color:{color}; font-size:15px;">{cfg["label"]}</strong>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                st.markdown(
                    f'<div style="font-size:13px; font-weight:700; color:#1A1A2E; '
                    f'margin-bottom:8px; line-height:1.4;">{hero_headline}</div>',
                    unsafe_allow_html=True,
                )

                if questions:
                    st.markdown(
                        f'<div style="font-size:11px; font-weight:700; color:{color}; '
                        f'text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px;">Top Questions</div>',
                        unsafe_allow_html=True,
                    )
                    for qa in questions:
                        q = qa.get("question", "")[:80]
                        st.markdown(
                            f'<div style="font-size:12px; color:#444; padding:4px 0 4px 8px; '
                            f'border-left:2px solid {color}; margin-bottom:4px;">❓ {q}</div>',
                            unsafe_allow_html=True,
                        )

                st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                st.components.v1.html(pdf_html, height=480, scrolling=True)

                st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
                st.download_button(
                    f"⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=result["pdf_filename"],
                    mime="application/pdf",
                    use_container_width=True,
                    key=f"dl_{persona_key}",
                )

                if st.button(
                    f"Select & Approve →",
                    key=f"select_{persona_key}",
                    use_container_width=True,
                    type="primary",
                ):
                    st.session_state.pdf_data = result["pdf_data"]
                    st.session_state.pdf_bytes = result["pdf_bytes"]
                    st.session_state.pdf_filename = result["pdf_filename"]
                    st.session_state.pdf_html = result["pdf_html"]
                    st.session_state.cover_message = result["cover_message"]
                    st.session_state.pdf_approved = False
                    st.session_state.pdf_skipped = False
                    st.session_state.pdf_sent = False
                    st.session_state.cover_editing_mode = False
                    st.session_state.switch_to_approval = True
                    st.rerun()
    else:
        st.info("Click the button above to generate all three persona PDFs side by side.")


def show_main_app():
    bda = st.session_state.bda_number
    lead = st.session_state.lead_number

    st.markdown(f"""
    <div class="main-header">
        <h1>🎯 Scaler Sales Agent</h1>
        <p>BDA: <strong>{bda}</strong> &nbsp;·&nbsp; Lead: <strong>{lead}</strong>
        &nbsp;·&nbsp; <a href="?reset=1" style="color: #FF6600;">Change numbers</a></p>
    </div>
    """, unsafe_allow_html=True)

    params = st.query_params
    if params.get("reset") == "1":
        st.session_state.onboarding_done = False
        st.session_state.bda_number = None
        st.session_state.lead_number = None
        st.query_params.clear()
        st.rerun()

    if st.session_state.get("switch_to_approval"):
        st.session_state.switch_to_approval = False
        st.components.v1.html("""
        <script>
        setTimeout(function() {
            var tabs = window.parent.document.querySelectorAll('button[role="tab"]');
            if (tabs && tabs[1]) { tabs[1].click(); }
        }, 300);
        </script>
        """, height=0)

    tab1, tab2, tab3 = st.tabs(["⚡ Pre-Sales Nudge", "📄 Post-Call PDF", "🔀 Compare Personas"])

    with tab1:
        show_pre_sales_tab()

    with tab2:
        show_post_call_tab()

    with tab3:
        show_compare_tab()


def main():
    init_session_state()
    check_ai_integration()
    preload_scaler_knowledge()

    if not st.session_state.onboarding_done:
        show_onboarding()
    else:
        show_main_app()


if __name__ == "__main__":
    main()
