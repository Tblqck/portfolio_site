# Portfolio Website — Full Structure & Utilities

## Tech Stack
- **Backend:** Flask (Python) — routes, templating, contact form handling
- **Templates:** Jinja2 — base layout, page inheritance
- **Styling:** Custom CSS + Tailwind CSS (CDN) — dark theme, utility classes
- **Interactivity:** Vanilla JavaScript — no heavy frameworks
- **Deployment:** Render / Railway / PythonAnywhere

---

## Project File Structure

```
portfolio_website/
├── app.py                    # Flask app, routes
├── config.py                 # App config (email, env vars)
├── requirements.txt          # Flask, python-dotenv, etc.
├── .env                      # Secret keys (not committed)
│
├── templates/
│   ├── base.html             # Master layout (nav, footer, meta)
│   ├── index.html            # Homepage / Hero
│   ├── about.html            # About Me
│   ├── projects.html         # Projects gallery
│   ├── project_detail.html   # Single project deep-dive
│   └── contact.html          # Contact page
│
├── static/
│   ├── css/
│   │   ├── main.css          # Global styles, variables, typography
│   │   ├── hero.css          # Hero section specific
│   │   ├── projects.css      # Project cards, grid
│   │   └── animations.css    # All keyframes and transitions
│   ├── js/
│   │   ├── main.js           # Init, scroll events, nav behavior
│   │   ├── particles.js      # Background particle/dot grid effect
│   │   ├── typewriter.js     # Typewriter effect on hero title
│   │   ├── scroll-reveal.js  # Elements animate in on scroll
│   │   └── contact.js        # Form validation and submission
│   └── img/
│       ├── profile.jpg       # Profile photo
│       └── og-preview.jpg    # Open Graph social share image
│
└── data/
    ├── projects.json         # Project data (title, stack, desc, links)
    └── skills.json           # Skills and proficiency levels
```

---

## Pages & Sections

### 1. Base Layout (`base.html`)
- Fixed top navigation bar (transparent → solid on scroll)
- Logo / name on left, nav links on right
- Mobile hamburger menu
- Side dot-navigation (desktop) — scrolls between sections
- Footer with social links and copyright
- Dark mode is the default and only mode

---

### 2. Homepage — Hero Section
**Purpose:** First impression, instant clarity on who you are.

**Elements:**
- Full-viewport dark hero
- Headline: `AI Engineer & Automation Developer`
- Subline: Name, location (Lagos, Nigeria)
- Short 1-line tagline pulled from professional summary
- Two CTA buttons: `[ View My Work ]` `[ GitHub ]`
- Typewriter effect cycling through roles:
  - "AI Engineer"
  - "Automation Developer"
  - "Data Scientist"
  - "Python Builder"
- Animated background: dot-grid or particle field (canvas-based)
- Scroll indicator arrow at bottom

---

### 3. About Me Page
**Purpose:** Humanize and give professional depth.

**Sections:**

#### Bio Block
- Professional summary from CV
- Profile photo (optional circular frame)
- Location, email, open-to-work status badge

#### Skills Grid
- Categorized skill tags with visual fill/bars:
  - Programming & AI: Python, ML, NLP, OpenAI APIs, Computer Vision
  - Data Engineering: Pipelines, ETL, SQLite, FAISS, JSON systems
  - Visualization: Matplotlib, Pandas, ReportLab, Excel
  - APIs & Bots: Telegram API, Google Drive API, REST APIs
  - Tools: Git, VS Code, AWS, Oracle VPS, YAML, Colab
- Skill bars animate in on scroll

#### Work Timeline
- Vertical timeline component
- Each entry: role, company, date range, bullet points
  - Head Data Scientist — Migrate AI (May 2025 – Present)
  - Data Analyst — Dulux Nigeria (Nov 2024 – Oct 2025)
  - Data Analyst — Ricochet (Nov 2022 – May 2023)

#### Education & Certifications
- BSc Political Science & Public Administration — Univ. of Uyo (2019)
- Graphics Design — RootHub (2020)
- Vulnerability Management — Qualys (2020)
- Data Analysis — FreeCodeCamp (2022)
- AI & Python — Harvard / FreeCodeCamp (2023)

#### Publications Strip
- Horizontal scrollable list of publications:
  - ApacheCon 2020, Apache Roadshow 2019, AWS Events 2023, IEEE GHTC 2022

---

### 4. Projects Page
**Purpose:** The core showcase — detailed, scannable, impressive.

**Layout:** Responsive card grid (3-col desktop, 2-col tablet, 1-col mobile)

**Each Project Card contains:**
- Project title
- One-line description
- Tech stack tags (cyan pill badges)
- Short paragraph (2–3 lines)
- GitHub link button
- Optional: status badge (Live / Archived / In Progress)
- Hover effect: cyan glow border + slight lift

**Projects to include:**
1. Cruisepay Integrity AI — Multi-agent Telegram intelligence system
2. AI Personal Finance Assistant Bot — Expense tracking + PDF analytics
3. Proxy Data Pipeline & Bot — Scraping, testing, classification (15+ sources)
4. Super Hero AI – Betting Analyzer — Computer vision + OCR + ML
5. Solana Auto-Trade System — Dual ML models + GeckoTerminal API
6. BritishMigrate Crawler — AI web crawler for UK immigration data
7. Construction Task Classifier — NLP text classification with transformers
8. Arbitrage Bot (CEX Monitor) — Crypto arbitrage with async execution

**Filtering Utility:**
- Filter buttons: `All` `AI/ML` `Bots` `Data` `Crypto`
- JavaScript tag-filter — no page reload
- Active filter highlights in cyan

#### Project Detail Page (`project_detail.html`)
- Full write-up per project
- Problem → Approach → Solution → Outcome format
- Tech stack breakdown
- Architecture diagram placeholder (Mermaid.js or image)
- Code snippet block (syntax highlighted)
- GitHub link + any live demo link

---

### 5. Contact Page
**Purpose:** Make it frictionless for employers/collaborators to reach out.

**Elements:**
- Headline: `Let's build something.`
- Email display: hansonabasiekeme2@gmail.com
- Contact form:
  - Name field
  - Email field
  - Subject dropdown (Job Opportunity / Collaboration / General)
  - Message textarea
  - Submit button with loading state
- Form handling: Flask route (`/contact` POST) → sends email via SMTP or EmailJS
- Success/error toast notification
- Social links row: GitHub, LinkedIn, Email

---

## Utilities & Features Catalogue

### Visual / UI Utilities
| Utility | Description |
|---|---|
| Particle background | Canvas-based animated dot grid on hero |
| Typewriter effect | Cycles through job titles on hero |
| Scroll reveal | Elements fade/slide in as user scrolls |
| Smooth scroll | Anchor nav scrolls smoothly between sections |
| Progress bar | Thin cyan bar at top of page showing scroll progress |
| Glowing cards | Project cards emit cyan glow on hover |
| Sticky nav | Navbar becomes solid + adds blur backdrop on scroll |
| Side dot nav | Clickable dots on right side track current section |
| Active nav highlight | Current page/section lights up in nav |
| Skill bar animation | Skill fill bars animate to % width on scroll into view |
| Timeline animation | Work history entries reveal sequentially on scroll |
| Mobile hamburger | Slide-in nav menu on mobile |

### Functional Utilities
| Utility | Description |
|---|---|
| Contact form | Flask POST handler, SMTP email send |
| Form validation | Client-side JS + server-side Python validation |
| Toast notifications | Success/error popup after form submit |
| Project tag filter | Filter projects by category with JS, no reload |
| Responsive layout | Mobile-first, works on all screen sizes |
| Keyboard navigation | Tab-accessible, aria labels on interactive elements |
| 404 page | Custom dark-themed error page |
| Open Graph meta tags | Social share preview (title, desc, image) |

### Performance Utilities
| Utility | Description |
|---|---|
| Lazy image loading | `loading="lazy"` on all images |
| Minified assets | CSS/JS minified for production |
| Gzip compression | Flask-Compress or server-level gzip |
| Font preloading | `<link rel="preload">` for web fonts |
| Static file caching | Cache headers on static assets |

### SEO & Discoverability
| Utility | Description |
|---|---|
| Meta title/description | Unique per page via Jinja2 blocks |
| Canonical URLs | Prevent duplicate content issues |
| Sitemap | `/sitemap.xml` route in Flask |
| robots.txt | `/robots.txt` static file |
| Structured data | JSON-LD schema for Person + CreativeWork |

### Developer Utilities
| Utility | Description |
|---|---|
| `data/projects.json` | Single source of truth for all project data |
| `data/skills.json` | Skills list with category + proficiency level |
| Jinja2 macros | Reusable card, badge, timeline-entry components |
| `.env` config | Email credentials, secret key, debug flag |
| Flask debug mode | Auto-reload during development |
| Requirements file | `pip install -r requirements.txt` one-command setup |

---

## Color & Typography Tokens

```css
/* Colors */
--bg-primary:     #0a0a0a;
--bg-secondary:   #111111;
--bg-card:        #1a1a1a;
--accent:         #00e5ff;   /* cyan */
--accent-dim:     #00b8cc;
--text-primary:   #ffffff;
--text-secondary: #a0a0a0;
--border:         #2a2a2a;

/* Typography */
--font-heading:   'Space Grotesk', sans-serif;
--font-body:      'Inter', sans-serif;
--font-mono:      'JetBrains Mono', monospace;
```

---

## Deployment Plan
1. Develop locally with `flask run`
2. Push to GitHub repo
3. Connect to Render (free tier) — auto-deploys on push
4. Set environment variables in Render dashboard
5. Custom domain optional (e.g. hanson.dev or abasiekeme.com)
