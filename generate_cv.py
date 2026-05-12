"""
CV PDF generator — uses ReportLab.
Run: python generate_cv.py
Outputs: static/docs/Abasiekeme_Hanson_CV.pdf
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT_DIR = os.path.join(os.path.dirname(__file__), "static", "docs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, "Abasiekeme_Hanson_CV.pdf")

# ── Palette ─────────────────────────────────────────────────────
INK       = colors.HexColor("#0d0d0d")
ACCENT    = colors.HexColor("#007a8c")
MUTED     = colors.HexColor("#555555")
RULE      = colors.HexColor("#cccccc")
ACCENT_BG = colors.HexColor("#e8f7fa")

W, H = A4
MAR = 18 * mm

# ── Styles ───────────────────────────────────────────────────────
def S(name, **kw):
    return ParagraphStyle(name, **kw)

BASE     = S("base",    fontName="Helvetica",       fontSize=9,  leading=14, textColor=INK)
NAME_ST  = S("name",    fontName="Helvetica-Bold",  fontSize=22, leading=26, textColor=INK)
TITLE_ST = S("title",   fontName="Helvetica",       fontSize=11, leading=16, textColor=ACCENT)
META_ST  = S("meta",    fontName="Helvetica",       fontSize=8.5,leading=13, textColor=MUTED)
SEC_ST   = S("sec",     fontName="Helvetica-Bold",  fontSize=10, leading=14, textColor=ACCENT,
             spaceBefore=10, spaceAfter=4)
ROLE_ST  = S("role",    fontName="Helvetica-Bold",  fontSize=9.5,leading=13, textColor=INK)
CO_ST    = S("co",      fontName="Helvetica",       fontSize=9,  leading=13, textColor=MUTED)
BODY_ST  = S("body",    fontName="Helvetica",       fontSize=8.5,leading=13, textColor=INK,
             spaceAfter=3)
BULLET   = S("bullet",  fontName="Helvetica",       fontSize=8.5,leading=12.5, textColor=INK,
             leftIndent=10, bulletIndent=0, spaceAfter=2)


def rule():
    return HRFlowable(width="100%", thickness=0.5, color=RULE, spaceAfter=6, spaceBefore=4)


def section(title):
    return [Paragraph(title.upper(), SEC_ST), rule()]


def job(role, company, dates, bullets):
    items = [
        Paragraph(role, ROLE_ST),
        Paragraph(f"{company} &nbsp;&nbsp;|&nbsp;&nbsp; {dates}", CO_ST),
        Spacer(1, 3),
    ]
    for b in bullets:
        items.append(Paragraph(f"• &nbsp;{b}", BULLET))
    items.append(Spacer(1, 8))
    return items


def project(title, stack, desc, github=None):
    link = f' &nbsp;<font color="{ACCENT.hexval()}" size="8"><a href="{github}">[GitHub]</a></font>' if github else ""
    items = [
        Paragraph(f"<b>{title}</b>{link}", ROLE_ST),
        Paragraph(f"<font color='#007a8c'>{stack}</font>", CO_ST),
        Paragraph(desc, BODY_ST),
        Spacer(1, 5),
    ]
    return items


def edu(degree, institution, year):
    return [
        Paragraph(f"<b>{degree}</b>", ROLE_ST),
        Paragraph(f"{institution} &nbsp;|&nbsp; {year}", CO_ST),
        Spacer(1, 5),
    ]


# ── Build document ───────────────────────────────────────────────
def build():
    doc = SimpleDocTemplate(
        OUT,
        pagesize=A4,
        leftMargin=MAR, rightMargin=MAR,
        topMargin=MAR,  bottomMargin=MAR,
    )

    story = []

    # ── Header ──────────────────────────────────────────────────
    story.append(Paragraph("ABASIEKEME EMMANUEL HANSON", NAME_ST))
    story.append(Paragraph("AI Engineer &amp; Automation Developer", TITLE_ST))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Lagos, Nigeria &nbsp;&nbsp;|&nbsp;&nbsp; "
        '<a href="mailto:hansonabasiekeme2@gmail.com">hansonabasiekeme2@gmail.com</a>'
        " &nbsp;&nbsp;|&nbsp;&nbsp; "
        '<a href="https://github.com/Tblqck">github.com/Tblqck</a>',
        META_ST
    ))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=10))

    # ── Summary ─────────────────────────────────────────────────
    story += section("Professional Summary")
    story.append(Paragraph(
        "Innovative and hands-on AI Engineer and Automation Developer with proven expertise "
        "in building intelligent systems that connect data, automation, and analytics. "
        "Experienced in Python-based system architecture, data pipelines, and AI integration, "
        "with successful deployments across personal finance, proxy intelligence, computer "
        "vision, and crypto trading frameworks. Former Head Data Scientist at Migrate AI, "
        "where I led the design of machine learning data pipelines and model-ready datasets.",
        BODY_ST
    ))
    story.append(Spacer(1, 6))

    # ── Experience ───────────────────────────────────────────────
    story += section("Work Experience")
    story += job(
        "Head Data Scientist",
        "Migrate AI (Jeff Africa)",
        "May 2025 – Present",
        [
            "Managed datasets from IoT, customer behaviour, and online platforms",
            "Designed data pipelines for AI model training",
            "Oversaw data cleaning, labelling, and transformation",
            "Collaborated with AI engineers and product managers",
        ]
    )
    story += job(
        "Data Analyst",
        "Dulux Nigeria",
        "Nov 2024 – Oct 2025",
        [
            "Analysed sales and market data for decision-making",
            "Built dashboards and reports using Excel and visualisation tools",
            "Monitored KPIs and generated actionable insights",
        ]
    )
    story += job(
        "Data Analyst",
        "Ricochet",
        "Nov 2022 – May 2023",
        [
            "Blockchain data analysis and reporting",
            "Cleaned and processed raw crypto and social data",
            "Ensured data privacy and security compliance",
        ]
    )

    # ── Key Projects ─────────────────────────────────────────────
    story += section("Key Technical Projects")
    story += project(
        "Cruisepay Integrity AI",
        "Python · AsyncIO · FAISS · pgvector · Supabase · SentenceTransformers · OpenAI",
        "Multi-agent Telegram intelligence and compliance system with real-time message "
        "ingestion, dual vector databases, and modular AI reasoning pipeline.",
    )
    story += project(
        "AI Personal Finance Assistant Bot",
        "Python · Pandas · Mixtral-8x7B · Matplotlib · ReportLab",
        "Smart Telegram bot for automated expense tracking, AI insights, and PDF analytics.",
        "https://github.com/Tblqck/Personal_finance"
    )
    story += project(
        "Solana Auto-Trade System",
        "Python · scikit-learn · GeckoTerminal API",
        "AI trading system for Solana tokens using dual ML models.",
        "https://github.com/Tblqck/Auto_solana_trade"
    )
    story += project(
        "Super Hero AI – Betting Analyzer",
        "Python · OpenCV · Tesseract OCR · scikit-learn",
        "Computer vision system for SportyBet outcome prediction using OCR and ML.",
    )
    story += project(
        "Proxy Data Pipeline & Bot",
        "Python · Threading · Requests · Telegram API",
        "Proxy scraping, testing, and classification system with 15+ sources.",
        "https://github.com/Tblqck/proxy_bot"
    )

    # ── Skills ───────────────────────────────────────────────────
    story += section("Skills")
    skills_data = [
        ["Programming & AI",    "Python, Machine Learning, NLP, OpenAI APIs, Computer Vision, OpenRouter"],
        ["Data Engineering",    "ETL Pipelines, FAISS, pgvector, SQLite, Pandas, JSON Systems"],
        ["APIs & Bots",         "Telegram Bot API, REST APIs, AsyncIO, Google Drive API"],
        ["Visualisation",       "Matplotlib, ReportLab, Pandas, Excel Dashboards"],
        ["Tools & Infra",       "Git, AWS, Oracle VPS, VS Code, Google Colab, Docker, YAML"],
    ]
    tbl = Table(
        [[Paragraph(f"<b>{r}</b>", CO_ST), Paragraph(v, BODY_ST)] for r, v in skills_data],
        colWidths=[(W - 2 * MAR) * 0.28, (W - 2 * MAR) * 0.72],
    )
    tbl.setStyle(TableStyle([
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS",(0, 0), (-1, -1), [colors.white, colors.HexColor("#f7f7f7")]),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 8))

    # ── Education ────────────────────────────────────────────────
    story += section("Education & Certifications")
    story += edu("BSc Political Science & Public Administration", "University of Uyo, Nigeria", "2019")
    story += edu("Graphics Design",            "RootHub, Akwa Ibom",   "2020")
    story += edu("Vulnerability Management",   "Qualys",               "2020")
    story += edu("Data Analysis",              "FreeCodeCamp",         "2022")
    story += edu("Artificial Intelligence & Python", "Harvard / FreeCodeCamp", "2023")

    # ── Publications ─────────────────────────────────────────────
    story += section("Publications")
    pubs = [
        ("ApacheCon 2020",      "Managing Transactions on Ethereum with Apache Airflow"),
        ("Apache Roadshow 2019","Customer Segmentation with Apache Unomi"),
        ("AWS Events 2023",     "AI and Data Integration in Business Automation"),
        ("IEEE GHTC 2022",      "Medical Data Digitization Challenges"),
    ]
    for venue, title in pubs:
        story.append(Paragraph(
            f'<font color="{ACCENT.hexval()}"><b>{venue}</b></font> &nbsp;— {title}',
            BODY_ST
        ))

    doc.build(story)
    print(f"  OK  {OUT}")


if __name__ == "__main__":
    print("\nGenerating CV PDF...\n")
    build()
    print("\nDone.\n")
