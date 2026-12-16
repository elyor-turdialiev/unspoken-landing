---
name: unspoken-site-qa
description: The checks every unspoken.global change must pass before Elio sees it: all 16 pages (4 pages × EN/RU/ES/DE) complete and matching, links and app links in the right language, no English left, sitemap, phone and laptop screenshots, accessibility and the quiet voice. Use before every preview, deploy or handoff.
---

# Unspoken website quality checks

Elio approves every preview before it goes live. He should never be the one to find a page in the wrong language, a broken layout or a line that breaks the quiet voice.

## Before every preview

1. **Page check** (needs only Python): `python3 .claude/skills/unspoken-site-qa/scripts/check.py` from the repo root. It catches:
   - a missing page, or a wrong language tag, canonical address or link-preview image
   - app links without the page's `?lang=`
   - links that send a reader to another language's page
   - a page whose layout differs from the English one
   - English left on a RU, ES or DE page
   - pages missing from `sitemap.xml`
   - `_redirects` missing the 404 rules for `/CLAUDE.md` and `/.claude/*` (on 2026-12-16 a Shifo session committed an old copy of its settings file and its notes were public for about an hour)

   Fix everything it reports; it must say OK.
2. **Read the changed text in all four languages** with the Proofread plugin, against `unspoken-brand`. Check:
   - the voice is quiet and literary
   - the familiar form (ты, tú, du)
   - no exclamation marks, no emojis
   - "Begin quietly" keeps its name
   - italics are used for emotion, as in English
3. **Look at it** in the built-in browser at phone size (390 × 844) and laptop size (1440 × 900), in all four languages. For a local look, serve the repo with `python3 -m http.server 8000`. Check:
   - no sideways scroll
   - long German words wrap cleanly
   - the example cards scroll smoothly
   - motion reaches its final state, including with reduced motion turned on
4. **Console:** no errors.
5. **Accessibility (WCAG 2.1 AA):**
   - text contrast at least 4.5:1 (ink-whisper on paper included)
   - visible keyboard focus
   - tap targets at least 44 × 44 px
   - alt text on images
6. **Privacy:**
   - no new third-party script, tracker or embed
   - the privacy pages still match what the app really does

## Report to Elio

Keep it short:
- the deploy preview link
- what changed
- anything that needs his decision or words

Number any steps he has to do himself and give them one at a time.
