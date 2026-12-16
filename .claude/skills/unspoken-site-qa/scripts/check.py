"""Unspoken website checks. Run from the repo root:  python3 .claude/skills/unspoken-site-qa/scripts/check.py
Needs only Python 3 (no installs). For every page (index, care, privacy, terms) in EN, RU, ES, DE it reports:
  1. a missing file, a wrong <html lang>, canonical address or link-preview image
  2. app links whose ?lang= is not the page's language
  3. links that send a reader to another language's page (the language menu is allowed)
  4. a page whose layout differs from the English one (a section added in one language only)
  5. English left on a RU/ES/DE page (a sentence of 4+ words, or a link's text, identical to the English page)
  6. pages missing from sitemap.xml
  7. hidden notes: _redirects lost the rules that stop CLAUDE.md and .claude/ being served
Exit code 1 if anything is found."""
import os, re, sys
from html.parser import HTMLParser

SITE = 'https://unspoken.global/'
PAGES = ['index', 'care', 'privacy', 'terms']
LANGS = ['en', 'ru', 'es', 'de']
INLINE = {'em', 'i', 'strong', 'b', 'span', 'br', 'small', 'svg', 'path', 'circle', 'line', 'rect', 'g', 'polyline'}
SKIP_TEXT = {'script', 'style', 'svg'}
SAME_IN_EVERY_LANGUAGE = {'Unspoken', 'unspoken', 'Instagram', 'Elio', 'EN', 'RU', 'ES', 'DE'}  # names: add new ones here


def fname(page, lang):
    return f'{page}.html' if lang == 'en' else f'{page}_{lang}.html'


def url(page, lang):
    if page == 'index':
        return SITE if lang == 'en' else f'{SITE}index_{lang}'
    return f'{SITE}{page}' + ('' if lang == 'en' else f'_{lang}')


def page_of(href):
    """Map an internal link to (page, lang), or None if it is not a page link."""
    h = href.split('#')[0].split('?')[0]
    if h.startswith(SITE):
        h = '/' + h[len(SITE):]
    if not h.startswith('/'):
        return None
    name = h.strip('/').removesuffix('.html')
    if name == '':
        return ('index', 'en')
    m = re.fullmatch(r'(index|care|privacy|terms)(?:_(ru|es|de))?', name)
    return (m.group(1), m.group(2) or 'en') if m else None


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang, self.canonical, self.og = None, None, None
        self.links, self.shape, self.text, self.link_text = [], [], [], []
        self.skip, self.in_a = 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'meta' and a.get('property') == 'og:image':
            self.og = a.get('content')
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'a':
            self.in_a += 1
        if tag in SKIP_TEXT:
            self.skip += 1
        if tag not in INLINE and tag not in ('meta', 'link', 'title', 'head', 'html', 'script', 'style'):
            self.shape.append(f"{tag}.{(a.get('class') or '').split(' ')[0]}")

    def handle_endtag(self, tag):
        if tag in SKIP_TEXT and self.skip:
            self.skip -= 1
        if tag == 'a' and self.in_a:
            self.in_a -= 1

    def handle_data(self, data):
        if not self.skip:
            t = re.sub(r'\s+', ' ', data).strip()
            if t:
                self.text.append(t)
                if self.in_a:
                    self.link_text.append(t)


def read(path):
    p = Page()
    with open(path, encoding='utf-8') as f:
        p.feed(f.read())
    return p


problems = []
for page in PAGES:
    en = read(fname(page, 'en')) if os.path.exists(fname(page, 'en')) else None
    for lang in LANGS:
        f = fname(page, lang)
        if not os.path.exists(f):
            problems.append(f'{f}: missing'); continue
        p = read(f)
        if p.lang != lang:
            problems.append(f'{f}: <html lang="{p.lang}">, should be "{lang}"')
        if p.canonical and p.canonical.rstrip('/') != url(page, lang).rstrip('/'):
            problems.append(f'{f}: canonical is {p.canonical}, should be {url(page, lang)}')
        if p.og:
            want = 'og-image.png' if lang == 'en' else f'og-image-{lang}.png'
            if not p.og.endswith(want):
                problems.append(f'{f}: link-preview image is {p.og.rsplit("/", 1)[-1]}, should be {want}')
        for h in p.links:
            if h.startswith('https://app.unspoken.global'):
                m = re.search(r'[?&]lang=([a-z]+)', h)
                if not m or m.group(1) != lang:
                    problems.append(f'{f}: app link {h} should carry ?lang={lang}')
                continue
            target = page_of(h)
            if target and target[1] != lang and target[0] != page:
                problems.append(f'{f}: link {h} sends {lang.upper()} readers to the {target[1].upper()} {target[0]} page')
        if en and lang != 'en':
            if p.shape != en.shape:
                i = next((k for k, (x, y) in enumerate(zip(en.shape, p.shape)) if x != y), min(len(en.shape), len(p.shape)))
                e = en.shape[i] if i < len(en.shape) else '(end)'
                o = p.shape[i] if i < len(p.shape) else '(end)'
                problems.append(f'{f}: layout differs from {fname(page, "en")} at element #{i + 1} ({o} here, {e} in English)')
            en_text = {t for t in en.text if len([w for w in t.split() if re.search('[A-Za-z]{2,}', w)]) >= 4}
            for t in p.text:
                if t in en_text and not t.startswith('"'):
                    problems.append(f'{f}: English left: "{t[:90]}"')
            en_links = {t for t in en.link_text if re.search('[A-Za-z]{3,}', t)} - SAME_IN_EVERY_LANGUAGE
            for t in p.link_text:
                if t in en_links and '@' not in t and not re.fullmatch(r'[\w.-]+\.[a-z]{2,}', t):  # skip emails and web addresses
                    problems.append(f'{f}: English link text left: "{t[:60]}"')

if os.path.exists('sitemap.xml'):
    locs = {l.rstrip('/') for l in re.findall(r'<loc>([^<]+)</loc>', open('sitemap.xml', encoding='utf-8').read())}
    for page in PAGES:
        for lang in LANGS:
            if url(page, lang).rstrip('/') not in locs:
                problems.append(f'sitemap.xml: missing {url(page, lang)}')

toml = open('netlify.toml', encoding='utf-8').read() if os.path.exists('netlify.toml') else ''
red = open('_redirects', encoding='utf-8').read() if os.path.exists('_redirects') else ''
for path in ('/CLAUDE.md', '/.claude/*'):
    p = re.escape(path)
    if not (re.search(r'from\s*=\s*"' + p + r'"[^\[]*status\s*=\s*404', toml) or re.search(r'(?m)^\s*' + p + r'\s+\S+\s+404', red)):
        problems.append(f'_redirects: no 404 rule for {path}; the internal notes would be public on unspoken.global')

problems = list(dict.fromkeys(problems))
print('\n'.join(problems) if problems else 'OK: all 16 pages complete, links in the right language, layouts match, no English left, sitemap complete, notes hidden')
sys.exit(1 if problems else 0)
