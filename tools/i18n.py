"""Bilingual pipeline: extract translatable runs from the zh page, and apply translations to produce the en page."""
import re, json, sys, glob, html as H
from bs4 import BeautifulSoup, NavigableString, Tag, Comment

CJK = re.compile(r'[㐀-鿿、。（），：；！？“”‘’《》【】]')
INLINE = {'a', 'b', 'strong', 'em', 'i', 'span', 'code', 'sup', 'sub', 'br', 'small', 'mark', 'u', 's', 'abbr', 'time', 'kbd', 'tspan', 'wbr'}
VOID = {'br', 'wbr', 'img', 'input'}
SKIP = {'script', 'style', 'math', 'head'}
ATTRS = ('title', 'placeholder', 'aria-label', 'alt', 'data-label', 'data-tip')

def has_block(t):
    if t.name in ('math',): return False
    if t.name not in INLINE: return True
    return any(isinstance(d, Tag) and d.name not in INLINE and not d.find_parent('math') and d.name != 'math' for d in t.descendants)

def runs(root):
    """Yield lists of sibling nodes forming maximal inline runs that contain CJK text."""
    for el in [root] + list(root.find_all(True)):
        if el.name in SKIP or el.find_parent(list(SKIP)): continue
        if el.name in INLINE and not has_block(el): continue
        cur = []
        def flush():
            if cur and CJK.search(''.join(n.get_text() if isinstance(n, Tag) else str(n) for n in cur)):
                yield list(cur)
        for ch in list(el.children):
            if isinstance(ch, Comment): continue
            if isinstance(ch, NavigableString) or (isinstance(ch, Tag) and (ch.name == 'math' or (ch.name in INLINE and not has_block(ch)))):
                cur.append(ch)
            else:
                yield from flush(); cur = []
        yield from flush()

def tokenize(nodes, pre=False):
    store, out = [], []
    def walk(n):
        if isinstance(n, Comment): return
        if isinstance(n, NavigableString):
            out.append(H.escape(str(n), quote=False)); return
        if n.name == 'math':
            store.append(str(n)); out.append(f'⟦m{len(store)-1}⟧'); return
        k = len(store)
        attrs = ''.join(f' {a}="{H.escape(" ".join(v) if isinstance(v, list) else v)}"' for a, v in n.attrs.items())
        store.append((f'<{n.name}{attrs}>', f'</{n.name}>'))
        if n.name in VOID: out.append(f'<t{k}/>'); return
        out.append(f'<t{k}>')
        for c in n.children: walk(c)
        out.append(f'</t{k}>')
    for n in nodes: walk(n)
    s = ''.join(out)
    lead = re.match(r'^\s*', s).group(0); trail = re.search(r'\s*$', s).group(0)
    key = s.strip()
    if not pre: key = re.sub(r'\s+', ' ', key)
    return key, store, lead, trail

def detok(s, store):
    s = re.sub('⟦m(\\d+)⟧', lambda m: store[int(m.group(1))], s)
    s = re.sub(r'<t(\d+)/>', lambda m: store[int(m.group(1))][0], s)
    s = re.sub(r'<t(\d+)>', lambda m: store[int(m.group(1))][0], s)
    s = re.sub(r'</t(\d+)>', lambda m: store[int(m.group(1))][1], s)
    return s

def is_pre(nodes):
    p = nodes[0].parent
    return p is not None and (p.name in ('pre', 'code') or p.find_parent('pre') is not None)

def extract(path, out):
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    keys = []
    for nodes in runs(soup.body):
        k = tokenize(nodes, is_pre(nodes))[0]
        if CJK.search(re.sub(r'<[^>]+>', '', k)): keys.append(k)
    for t in soup.find_all(True):
        for a in ATTRS:
            v = t.get(a)
            if isinstance(v, str) and CJK.search(v): keys.append(v.strip())
    if soup.title and CJK.search(soup.title.get_text()): keys.append(soup.title.get_text().strip())
    for m in soup.find_all('meta'):
        if m.get('content') and CJK.search(m['content']): keys.append(m['content'].strip())
    uniq = list(dict.fromkeys(keys))
    json.dump(uniq, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(keys), 'runs', len(uniq), 'unique', sum(len(CJK.findall(u)) for u in uniq), 'cjk')

def load_tr():
    src = json.load(open('/tmp/work/i18n/units.json', encoding='utf-8'))
    tr = {}
    for f in sorted(glob.glob('/tmp/work/i18n/en_*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for i, v in d.items(): tr[src[int(i)]] = v
    extra = '/tmp/work/i18n/extra.json'
    try: tr.update(json.load(open(extra, encoding='utf-8')))
    except FileNotFoundError: pass
    return tr

def apply(path, out):
    tr = load_tr()
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    miss = []
    for nodes in list(runs(soup.body)):
        pre = is_pre(nodes)
        k, store, lead, trail = tokenize(nodes, pre)
        if not CJK.search(re.sub(r'<[^>]+>', '', k)): continue
        if k not in tr: miss.append(k); continue
        frag = BeautifulSoup(lead + detok(tr[k], store) + trail, 'html.parser')
        first = nodes[0]
        for c in list(frag.contents): first.insert_before(c)
        for n in nodes: n.extract()
    for t in soup.find_all(True):
        for a in ATTRS:
            v = t.get(a)
            if isinstance(v, str) and CJK.search(v):
                if v.strip() in tr: t[a] = tr[v.strip()]
                else: miss.append(v.strip())
    if soup.title and soup.title.string and soup.title.string.strip() in tr: soup.title.string = tr[soup.title.string.strip()]
    for m in soup.find_all('meta'):
        c = m.get('content')
        if c and c.strip() in tr: m['content'] = tr[c.strip()]
    soup.html['lang'] = 'en'
    # JS string literals
    jsu = json.load(open('/tmp/work/i18n/js_units.json', encoding='utf-8'))
    jse = json.load(open('/tmp/work/i18n/js_en.json', encoding='utf-8'))
    jmap = {jsu[int(k)]: v for k, v in jse.items()}
    lit = re.compile(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`")
    def rl(m):
        q = m.group(0)[0]; v = m.group(1) if q == "'" else (m.group(2) if q == '"' else m.group(3))
        return q + jmap[v] + q if v in jmap else m.group(0)
    for sc in soup.find_all('script'):
        if sc.string and CJK.search(sc.string): sc.string.replace_with(lit.sub(rl, sc.string))
    for sc in soup.find_all('script'):
        if sc.string and '`${d.area} (${d.en})`' in sc.string:
            sc.string.replace_with(sc.string.replace('`${d.area} (${d.en})`', 'd.en'))
    # language switch
    for a in soup.select('a.lang-switch'):
        a['href'] = 'index.html'; a['hreflang'] = 'zh'; a['lang'] = 'zh'; a.string = '中文'
    # search index of the data source directory
    for tr in soup.select('#dsBody tr'):
        tr['data-q'] = ' '.join(tr.get_text(' ').split()).lower()
    open(out, 'w', encoding='utf-8').write(str(soup))
    print('missing', len(miss)); return miss

if __name__ == '__main__':
    {'extract': extract, 'apply': apply}[sys.argv[1]](sys.argv[2], sys.argv[3])
