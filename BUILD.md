# Portfolio Build Tracker

## Stack
Flask · Jinja2 · Vanilla CSS/JS · Python assets
Design ref: Logitech dark concrete aesthetic — near-black interior, right-side spotlight, cyan accent

---

## Legend
- `[ ]` — not started
- `[~]` — in progress
- `[x]` — done

---

## Phase 1 — Foundation
| Status | File | Purpose |
|--------|------|---------|
| `[x]` | `concept.md` | Vision document |
| `[x]` | `structure.md` | Full site blueprint |
| `[x]` | `generate_assets.py` | PNG asset generator |
| `[x]` | `static/img/hero-bg.png` | Near-black concrete hero background |
| `[x]` | `static/img/outer-texture.png` | Rough concrete — inner sections |
| `[x]` | `static/img/product-spotlight.png` | RGBA elliptical spotlight overlay |
| `[x]` | `static/img/project-card-bg.png` | Dark card with rim light |
| `[x]` | `static/img/circle-decoration.png` | Concentric rings decoration |
| `[x]` | `static/img/hero-glow.png` | Cyan radial bloom |
| `[x]` | `static/img/annotation-dot.png` | Callout dot |
| `[x]` | `static/img/nav-dot-active.png` | Active side-nav dot |
| `[x]` | `static/img/nav-dot.png` | Inactive side-nav dot |
| `[x]` | `static/img/profile-placeholder.png` | Avatar placeholder |
| `[x]` | `static/img/og-preview.png` | Social share card |
| `[x]` | `static/img/project-placeholder.png` | Default project image |
| `[x]` | `static/img/dot-grid.png` | Repeating dot tile |
| `[x]` | `static/img/divider.png` | Section divider |
| `[x]` | `static/img/favicon.png` | Browser tab icon |

---

## Phase 2 — Flask Skeleton
| Status | File | Purpose |
|--------|------|---------|
| `[x]` | `requirements.txt` | Python dependencies |
| `[x]` | `app.py` | Flask routes |
| `[x]` | `.env.example` | Environment variable template |
| `[x]` | `data/projects.json` | All 8 project entries |
| `[x]` | `data/skills.json` | Skills categories + stats |

---

## Phase 3 — Main Page (Homepage)
| Status | File | Purpose |
|--------|------|---------|
| `[x]` | `templates/base.html` | Master layout — nav, side dots, social strip, footer |
| `[x]` | `templates/index.html` | Homepage — 4 sections (hero / featured / skills / cta) |
| `[x]` | `static/css/main.css` | Global styles, variables, nav, footer, utilities |
| `[x]` | `static/css/hero.css` | Hero + inner section styles |
| `[x]` | `static/css/animations.css` | Keyframes and transitions |
| `[x]` | `static/js/main.js` | Nav scroll, side dots, counter, scroll reveal, hamburger |
| `[x]` | `static/js/typewriter.js` | Typewriter effect on hero headline |

---

## Phase 4 — About Page
| Status | File | Purpose |
|--------|------|---------|
| `[x]` | `templates/about.html` | Profile hero, experience timeline, skills, education, publications |
| `[x]` | `static/css/about.css` | About page specific styles |
| `[x]` | `generate_cv.py` | ReportLab PDF generator |
| `[x]` | `static/docs/Abasiekeme_Hanson_CV.pdf` | Downloadable CV |

---

## Phase 5 — Projects Page
| Status | File | Purpose |
|--------|------|---------|
| `[ ]` | `templates/projects.html` | Full project grid with tag filter |
| `[ ]` | `templates/project_detail.html` | Single project deep-dive |
| `[ ]` | `static/css/projects.css` | Card grid, filter, detail page |
| `[ ]` | `static/js/filter.js` | Tag-based project filter |

---

## Phase 6 — Contact Page
| Status | File | Purpose |
|--------|------|---------|
| `[ ]` | `templates/contact.html` | Form + social links |
| `[ ]` | `static/js/contact.js` | Form validation + AJAX submit |
| `[ ]` | Contact route in `app.py` | Flask POST handler + SMTP |

---

## Phase 7 — Polish & Deploy
| Status | Task |
|--------|------|
| `[ ]` | Custom 404 page |
| `[ ]` | SEO meta tags (all pages) |
| `[ ]` | sitemap.xml route |
| `[ ]` | robots.txt |
| `[ ]` | Minify CSS/JS |
| `[ ]` | Test on mobile |
| `[ ]` | Deploy to Render |
| `[ ]` | Custom domain (optional) |

---

## Current Session
**Building:** Phase 2 + Phase 3 (skeleton + main page)
**Next:** Phase 4 — About page
