import streamlit as st
from groq import Groq
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from datetime import datetime
import io
import json
 
st.set_page_config(
    page_title="Supply Chain Disruption Tracker",
    page_icon="⛓️",
    layout="wide",
    initial_sidebar_state="collapsed"
)
 
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&display=swap');
 
:root {
    --bg: #0a0e1a;
    --card: #0f1929;
    --border: #1e2d45;
    --accent: #00d4ff;
    --accent2: #ff6b35;
    --text: #e2e8f0;
    --muted: #64748b;
}
html, body, [class*="css"] {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif;
}
.stApp { background-color: var(--bg) !important; }
.hero-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2rem;
}
.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: -1px;
    margin: 0;
    text-shadow: 0 0 30px rgba(0,212,255,0.3);
}
.hero-sub {
    font-size: 0.95rem;
    color: var(--muted);
    margin-top: 0.4rem;
}
.input-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 2px;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}
.stTextInput > div > div > input {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}
.stTextInput > div > div > input::placeholder { color: var(--muted) !important; }
.stButton > button {
    background: linear-gradient(135deg, #00d4ff 0%, #0077cc 100%) !important;
    color: #000 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 8px !important;
    width: 100% !important;
    margin-top: 0.5rem;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 25px rgba(0,212,255,0.35) !important;
}
.stDownloadButton > button {
    background: linear-gradient(135deg, #ff6b35 0%, #cc4400 100%) !important;
    color: #fff !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    letter-spacing: 1.5px !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 8px !important;
    width: 100% !important;
    padding: 0.75rem !important;
}
.risk-badge {
    display: inline-block;
    padding: 0.4rem 1.2rem;
    border-radius: 20px;
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}
.risk-low      { background: rgba(0,230,118,0.15); color: #00e676; border: 1px solid rgba(0,230,118,0.4); }
.risk-medium   { background: rgba(255,214,0,0.15);  color: #ffd600; border: 1px solid rgba(255,214,0,0.4); }
.risk-high     { background: rgba(255,107,53,0.15); color: #ff6b35; border: 1px solid rgba(255,107,53,0.4); }
.risk-critical { background: rgba(255,23,68,0.15);  color: #ff1744; border: 1px solid rgba(255,23,68,0.4); }
.analysis-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.6rem;
    margin-bottom: 1.2rem;
}
.card-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 2.5px;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 1rem;
    padding-bottom: 0.6rem;
    border-bottom: 1px solid var(--border);
}
.card-body {
    font-size: 0.97rem;
    line-height: 1.8;
    color: var(--text);
}
.result-header {
    background: #0f1929;
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent);
    border-radius: 12px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.5rem;
}
.result-query {
    font-family: 'Space Mono', monospace;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text);
    margin: 0 0 0.4rem 0;
}
.result-meta { font-size: 0.82rem; color: var(--muted); }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)
 
 
def get_groq_client():
    try:
        return Groq(api_key=st.secrets["GROQ_API_KEY"])
    except Exception:
        st.error("GROQ_API_KEY not found. Please add it to your Streamlit secrets.")
        st.stop()
 
 
def analyze_supply_chain(industry, region):
    client = get_groq_client()
 
    system_prompt = """You are a senior supply chain risk consultant with 20+ years of experience across global manufacturing, logistics, raw material sourcing, trade policy, and regional economics. Your job is to produce highly specific, articulate, and direct supply chain disruption analyses for ANY industry and region combination — including niche and hyper-local ones.
 
You MUST be specific to the exact industry and region provided. Do NOT give generic answers. For example:
- "Silk Garments in West Bengal" → discuss Murshidabad/Malda weaving clusters, mulberry silk sourcing from Karnataka/China, MSME powerloom vulnerabilities, Bengal government handloom schemes, export through Kolkata port, GI tag implications, raw silk price volatility.
- "Basmati Rice in Punjab" → discuss Karnal/Amritsar procurement hubs, MSP policies, APEDA export regulations, water table depletion, Pakistan border trade restrictions, UAE/Saudi import bans history.
 
That level of specificity is MANDATORY for every input.
 
Return ONLY a valid JSON object with exactly these keys — no preamble, no markdown, no extra text:
{
  "risk_level": "LOW" or "MEDIUM" or "HIGH" or "CRITICAL",
  "risk_score": integer between 1 and 100,
  "executive_summary": "2-3 direct, punchy sentences summarizing the situation. No fluff. Name the core problem immediately.",
  "current_disruptions": "4-6 detailed paragraphs. Name specific locations, supplier clusters, trade routes, policies, infrastructure issues, and recent events causing disruption. Be direct and articulate. No bullet points — flowing paragraphs only.",
  "root_causes": "3-4 detailed paragraphs explaining WHY these disruptions exist. Cover structural, policy, geographic, economic, and geopolitical root causes specific to this industry and region.",
  "impact_assessment": "2-3 paragraphs on who gets hurt and how. Cover upstream suppliers, manufacturers, exporters, workers, retailers, and end consumers. Quantify with numbers and percentages where possible.",
  "alternatives_and_recommendations": "5-7 detailed paragraphs giving concrete, actionable alternatives. Name actual alternative sourcing regions, substitute materials, logistics rerouting options, supplier diversification strategies, government schemes to leverage (with scheme names), technology tools, and financing options. Be specific — name real places, real schemes, real materials, real companies where relevant.",
  "key_action_items": ["Action 1 — specific and immediately actionable", "Action 2", "Action 3", "Action 4", "Action 5"]
}"""
 
    user_message = f"Analyze supply chain disruptions for:\nINDUSTRY: {industry}\nREGION: {region}\n\nProvide a comprehensive, consultant-grade analysis specific to this exact industry-region combination."
 
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        max_tokens=3000,
        temperature=0.3
    )
 
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    return json.loads(raw)
 
 
def generate_pdf(data, industry, region):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch
    )
 
    navy  = colors.HexColor("#0a0e1a")
    accent = colors.HexColor("#00d4ff")
    accent2 = colors.HexColor("#ff6b35")
    light_bg = colors.HexColor("#0f1929")
    white = colors.white
    muted = colors.HexColor("#64748b")
 
    risk_colors = {
        "LOW":      colors.HexColor("#00e676"),
        "MEDIUM":   colors.HexColor("#ffd600"),
        "HIGH":     colors.HexColor("#ff6b35"),
        "CRITICAL": colors.HexColor("#ff1744"),
    }
 
    styles = getSampleStyleSheet()
 
    title_style = ParagraphStyle("title_style", fontSize=22, fontName="Helvetica-Bold",
        textColor=accent, alignment=TA_CENTER, spaceAfter=6)
    subtitle_style = ParagraphStyle("subtitle_style", fontSize=11, fontName="Helvetica",
        textColor=muted, alignment=TA_CENTER, spaceAfter=4)
    section_style = ParagraphStyle("section_style", fontSize=9, fontName="Helvetica-Bold",
        textColor=accent, spaceAfter=6, spaceBefore=14, leading=12,
        borderPad=4)
    body_style = ParagraphStyle("body_style", fontSize=10, fontName="Helvetica",
        textColor=colors.HexColor("#e2e8f0"), leading=16, spaceAfter=8)
    bullet_style = ParagraphStyle("bullet_style", fontSize=10, fontName="Helvetica",
        textColor=colors.HexColor("#e2e8f0"), leading=16, spaceAfter=4,
        leftIndent=14, bulletIndent=0)
 
    story = []
 
    # Title block
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("SUPPLY CHAIN DISRUPTION TRACKER", title_style))
    story.append(Paragraph("AI-Powered Risk Intelligence Report", subtitle_style))
    story.append(Spacer(1, 0.1 * inch))
 
    # Meta table
    risk_lvl = data.get("risk_level", "MEDIUM").upper()
    risk_color = risk_colors.get(risk_lvl, colors.HexColor("#ffd600"))
    meta_data = [
        ["Industry", industry.title(), "Region", region.title()],
        ["Risk Level", risk_lvl, "Risk Score", f"{data.get('risk_score', 50)}/100"],
        ["Generated", datetime.now().strftime("%B %d, %Y"), "Analyst", "AI Consulting Engine"],
    ]
    meta_table = Table(meta_data, colWidths=[1.2*inch, 2.5*inch, 1.2*inch, 2.5*inch])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), light_bg),
        ("TEXTCOLOR",   (0,0), (-1,-1), colors.HexColor("#e2e8f0")),
        ("TEXTCOLOR",   (0,0), (0,-1), accent),
        ("TEXTCOLOR",   (2,0), (2,-1), accent),
        ("FONTNAME",    (0,0), (-1,-1), "Helvetica"),
        ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME",    (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("GRID",        (0,0), (-1,-1), 0.5, colors.HexColor("#1e2d45")),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [light_bg, colors.HexColor("#111827")]),
        ("PADDING",     (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.2 * inch))
    story.append(HRFlowable(width="100%", thickness=1, color=accent, spaceAfter=10))
 
    # Sections
    sections = [
        ("EXECUTIVE SUMMARY",               data.get("executive_summary", "")),
        ("CURRENT DISRUPTIONS",             data.get("current_disruptions", "")),
        ("ROOT CAUSES",                     data.get("root_causes", "")),
        ("IMPACT ASSESSMENT",               data.get("impact_assessment", "")),
        ("ALTERNATIVES & RECOMMENDATIONS",  data.get("alternatives_and_recommendations", "")),
    ]
 
    for title, content in sections:
        story.append(Paragraph(f"— {title}", section_style))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#1e2d45"), spaceAfter=6))
        for para in content.split("\n\n"):
            para = para.strip()
            if para:
                story.append(Paragraph(para, body_style))
        story.append(Spacer(1, 0.1 * inch))
 
    # Key Action Items
    story.append(Paragraph("— KEY ACTION ITEMS", section_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#1e2d45"), spaceAfter=6))
    for i, item in enumerate(data.get("key_action_items", []), 1):
        story.append(Paragraph(f"{i}.  {item}", bullet_style))
 
    story.append(Spacer(1, 0.2 * inch))
    story.append(HRFlowable(width="100%", thickness=0.5, color=muted, spaceAfter=6))
    story.append(Paragraph(
        "This report is AI-generated for strategic reference purposes. Validate with on-ground intelligence before making business decisions.",
        ParagraphStyle("footer", fontSize=8, fontName="Helvetica", textColor=muted, alignment=TA_CENTER)
    ))
 
    doc.build(story)
    buffer.seek(0)
    return buffer
 
 
def risk_badge_html(level):
    icons    = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🟠", "CRITICAL": "🔴"}
    classes  = {"LOW": "risk-low", "MEDIUM": "risk-medium", "HIGH": "risk-high", "CRITICAL": "risk-critical"}
    css_cls  = classes.get(level, "risk-medium")
    icon     = icons.get(level, "🟡")
    return f'<span class="risk-badge {css_cls}">{icon} {level} RISK</span>'
 
 
def analysis_card_html(icon, title, content):
    formatted = content.replace("\n\n", "</p><p>").replace("\n", "<br>")
    return f"""
    <div class="analysis-card">
        <div class="card-title">{icon}&nbsp; {title}</div>
        <div class="card-body"><p>{formatted}</p></div>
    </div>"""
 
 
# ─── MAIN UI ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <div class="hero-title">⛓ SUPPLY CHAIN DISRUPTION TRACKER</div>
    <div class="hero-sub">AI-powered risk intelligence — hyper-specific, consultant-grade analysis</div>
</div>
""", unsafe_allow_html=True)
 
col1, col2, col3 = st.columns([2, 2, 1])
 
with col1:
    st.markdown('<div class="input-label">🏭 Industry</div>', unsafe_allow_html=True)
    industry = st.text_input(
        label="industry_input",
        label_visibility="collapsed",
        placeholder="e.g. Silk Garments, Semiconductors, Basmati Rice...",
        key="industry"
    )
 
with col2:
    st.markdown('<div class="input-label">🌍 Region</div>', unsafe_allow_html=True)
    region = st.text_input(
        label="region_input",
        label_visibility="collapsed",
        placeholder="e.g. West Bengal, Southeast Asia, Maharashtra...",
        key="region"
    )
 
with col3:
    st.markdown('<div class="input-label">&nbsp;</div>', unsafe_allow_html=True)
    analyze_btn = st.button("🔍 ANALYZE", use_container_width=True)
 
# ─── ANALYSIS ───────────────────────────────────────────────────────────────────
if analyze_btn:
    if not industry.strip() or not region.strip():
        st.warning("Please fill in both Industry and Region before analyzing.")
    else:
        with st.spinner(f"Analyzing {industry.strip()} supply chain in {region.strip()}..."):
            try:
                data = analyze_supply_chain(industry.strip(), region.strip())
 
                risk_lvl   = data.get("risk_level", "MEDIUM").upper()
                risk_score = data.get("risk_score", 50)
 
                st.markdown(f"""
                <div class="result-header">
                    <div class="result-query">📊 {industry.strip().title()} — {region.strip().title()}</div>
                    <div class="result-meta">Supply Chain Risk Analysis &nbsp;·&nbsp; Generated {datetime.now().strftime("%B %d, %Y")}</div>
                    <div style="margin-top:0.8rem;">
                        {risk_badge_html(risk_lvl)}
                        <span style="font-family:'Space Mono',monospace; font-size:0.78rem; color:var(--muted); margin-left:1rem;">
                            Risk Score: <strong style="color:var(--text);">{risk_score}/100</strong>
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
 
                # Executive Summary
                st.markdown(f"""
                <div class="analysis-card" style="border-top:2px solid var(--accent2);">
                    <div class="card-title">⚡&nbsp; EXECUTIVE SUMMARY</div>
                    <div class="card-body" style="font-size:1.05rem; font-weight:500; color:#c8d8f0;">
                        {data.get("executive_summary", "")}
                    </div>
                </div>
                """, unsafe_allow_html=True)
 
                left, right = st.columns(2)
 
                with left:
                    st.markdown(analysis_card_html("🔥", "CURRENT DISRUPTIONS",   data.get("current_disruptions", "")), unsafe_allow_html=True)
                    st.markdown(analysis_card_html("🧩", "ROOT CAUSES",            data.get("root_causes", "")),         unsafe_allow_html=True)
 
                with right:
                    st.markdown(analysis_card_html("📉", "IMPACT ASSESSMENT",      data.get("impact_assessment", "")),   unsafe_allow_html=True)
 
                    items = data.get("key_action_items", [])
                    items_html = "".join([
                        f'<li style="margin-bottom:0.6rem;padding:0.5rem 0.8rem;background:rgba(0,212,255,0.05);border-radius:6px;border-left:3px solid var(--accent);">{item}</li>'
                        for item in items
                    ])
                    st.markdown(f"""
                    <div class="analysis-card">
                        <div class="card-title">✅&nbsp; KEY ACTION ITEMS</div>
                        <div class="card-body">
                            <ul style="list-style:none;padding:0;margin:0;">{items_html}</ul>
                        </div>
                    </div>""", unsafe_allow_html=True)
 
                # Alternatives full width
                st.markdown(analysis_card_html(
                    "🔄", "ALTERNATIVES & RECOMMENDATIONS — DETAILED",
                    data.get("alternatives_and_recommendations", "")
                ), unsafe_allow_html=True)
 
                # PDF Download
                st.markdown("---")
                st.markdown("<p style='color:#64748b; font-size:14px; text-align:center;'>📄 Download the complete analysis as a professional PDF report</p>", unsafe_allow_html=True)
 
                c1, c2, c3 = st.columns([1, 2, 1])
                with c2:
                    with st.spinner("Preparing PDF..."):
                        pdf_buffer = generate_pdf(data, industry.strip(), region.strip())
                    filename = f"Supply_Chain_Risk_{industry.strip().replace(' ','_')}_{region.strip().replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
                    st.download_button(
                        label="📥 DOWNLOAD FULL REPORT AS PDF",
                        data=pdf_buffer,
                        file_name=filename,
                        mime="application/pdf",
                        use_container_width=True
                    )
 
                st.markdown("""
                <div style="text-align:center;margin-top:1rem;">
                    <span style="font-size:0.75rem;color:var(--muted);font-family:'Space Mono',monospace;">
                        ⚠️ AI-generated for strategic reference. Validate with on-ground intelligence before decisions.
                    </span>
                </div>""", unsafe_allow_html=True)
 
            except Exception as e:
                st.error(f"Analysis failed. Please try again. Error: {str(e)}")
                st.info("Tip: Make sure your GROQ_API_KEY is correctly set in Streamlit secrets.")
 
else:
    st.markdown("""
    <div style="text-align:center;padding:3rem 0;opacity:0.4;">
        <div style="font-size:3rem;margin-bottom:1rem;">⛓️</div>
        <div style="font-family:'Space Mono',monospace;font-size:0.85rem;color:var(--muted);letter-spacing:2px;">
            ENTER INDUSTRY + REGION AND HIT ANALYZE
        </div>
    </div>""", unsafe_allow_html=True)