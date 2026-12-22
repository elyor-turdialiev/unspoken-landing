# unspoken.global (website): rules for every session

The marketing site for Unspoken, "the quiet place on the internet". Its one job is to bring a visitor to **Begin quietly**, which opens the app (app.unspoken.global, a separate repo: `elyor-turdialiev/inner-wordsmith`). Owner: Elio.

## Skills: read the matching one before you work

| Task | Skill |
|---|---|
| Any copy, page or visual | `unspoken-brand` (`.claude/skills/`): product, look, voice, main buttons. The same file lives in the app repo; change both together. |
| Reviewing text in EN/RU/ES/DE | the Proofread plugin; `unspoken-brand` "Languages" comes first |
| Sales copy (headline, sections, the offer) | the Website Copywriting plugin; never invent quotes, numbers or proof |
| Before every preview | `unspoken-site-qa`: its script checks all 16 pages, link languages, layouts, English left and the sitemap |
| Netlify settings | the Netlify plugin's skills |
| UI design, accessibility | `frontend-design`, `design:accessibility-review`, `design:ux-copy` |

## Hard rules

- **Four languages everywhere:** EN, RU, ES, DE. No English left on another language's page.
- **Privacy is the product.** No tracking, no third-party scripts, nothing that could identify a visitor. The privacy pages must match what the app really does.
- **No emojis, no exclamation marks**, nothing that breaks the quiet voice.
- **Preview before live.** Branch `main` is production (Netlify). Elio approves a deploy preview first.
- Ask Elio before any paid service: cost, tradeoffs, the native alternative.

## How the site works

Plain HTML; each page carries its own `<style>` block and scripts. No build step; Netlify publishes the repo as it is.

- **Every page exists four times:** `index.html`, `care.html`, `privacy.html`, `terms.html` (English) and the same name with `_ru`, `_es`, `_de`. **A change to one page goes into all four language files.** Each language also has its own link-preview image (`og-image*.png`).
- Links into the app carry the page language: `https://app.unspoken.global/?lang=en` (or `ru`, `es`, `de`).
- The footer is the same on all 16 pages: "Contact us" with thin email and Instagram icons, then Privacy and Terms.
- Fonts are self-hosted in `fonts/` (Fraunces, Inter Tight, and Lora for Cyrillic headings; OFL licences beside them), loaded by `fonts/fonts.css`. Never link Google Fonts or any other outside host.
- `sitemap.xml`, `robots.txt`, `site.webmanifest` and the icons sit at the root. Update the sitemap when a page is added.
- `_redirects` keeps `CLAUDE.md` and `.claude/` from being served. Keep it when you add files.

## Open questions for Elio (don't fix without asking)

- The README is two lines; it should say what the site is and how to change it.

## Keep this file current

Update this file and the README whenever structure or rules change, so the next session or a programmer can continue.
