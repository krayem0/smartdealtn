# Rebuilds each product share page (/<slug>/index.html) as a full copy of index.html
# with that product's title and preview tags, so ad links open the store directly
# (no redirect). Run after any change to index.html:  python3 tools/gen_share_pages.py
import os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
HEADTAGS = re.compile(r'^<(title>.*</title>|meta (name="description"|property="og:[^"]+"|name="twitter:[^"]+")[^>]*>|link rel="canonical"[^>]*>)\n', re.M)
def tags(s):
    return [m.group(0) for m in HEADTAGS.finditer(s)]
for slug in sorted(os.listdir(ROOT)):
    f = os.path.join(ROOT, slug, 'index.html')
    if not os.path.isfile(f) or slug in ('assets', 'tools'): continue
    old = open(f, encoding='utf-8').read()
    meta = {}
    for t in ['title', 'description', 'og:title', 'og:description', 'og:image']:
        if t == 'title': m = re.search(r'<title>(.*?)</title>', old)
        elif t == 'description': m = re.search(r'<meta name="description" content="([^"]*)"', old)
        else: m = re.search(r'<meta property="%s" content="([^"]*)"' % t, old)
        if not m: raise SystemExit('missing %s in %s' % (t, f))
        meta[t] = m.group(1)
    url = 'https://smartdealtn.com/%s/' % slug
    new = ('<title>{title}</title>\n<meta name="description" content="{description}">\n'
           '<meta property="og:type" content="product">\n<meta property="og:site_name" content="Smart Deal TN">\n'
           '<meta property="og:url" content="{url}">\n<meta property="og:title" content="{ogt}">\n'
           '<meta property="og:description" content="{ogd}">\n<meta property="og:image" content="{img}">\n'
           '<meta property="og:locale" content="ar_TN">\n<meta name="twitter:card" content="summary_large_image">\n'
           '<meta name="twitter:title" content="{ogt}">\n<meta name="twitter:description" content="{ogd}">\n'
           '<meta name="twitter:image" content="{img}">\n<link rel="canonical" href="{url}">\n').format(
        title=meta['title'], description=meta['description'], url=url, ogt=meta['og:title'], ogd=meta['og:description'], img=meta['og:image'])
    first = True
    def rep(m):
        global first
        if first:
            first = False
            return new
        return ''
    out = HEADTAGS.sub(rep, base)
    assert not first, 'no head tags in index.html'
    open(f, 'w', encoding='utf-8').write(out)
    print('rebuilt', slug)
