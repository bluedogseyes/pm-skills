"""Edit a .docx resume with small operations and keep its formatting.

Usage: python tailor.py base.docx ops.json tailored.docx
Needs: pip install python-docx
"""
import sys, json, copy, re, docx, os
src, ops_file, out = sys.argv[1:4]
d = docx.Document(src); ops = json.load(open(ops_file))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
# review comments from the main resume must not reach the tailored copy
for tag in ('commentRangeStart', 'commentRangeEnd', 'commentReference'):
    for e in list(d.element.iter(W + tag)): e.getparent().remove(e)
for rid, r in list(d.part.rels.items()):
    if 'comments' in r.reltype.lower(): del d.part.rels[rid]
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
full = lambda p: ''.join(r.text for r in p.runs)
def one(start):
    m = [p for p in d.paragraphs if norm(p.text) == norm(start)] or \
        [p for p in d.paragraphs if norm(p.text).startswith(norm(start))]
    if len(m) != 1: sys.exit(f'{len(m)} paragraphs start with: {start!r}. Use a longer start.')
    return m[0]
def swap(p, old, new):
    t = full(p)
    if t.count(old) != 1: sys.exit(f'{t.count(old)} matches of {old!r} in: {t[:60]!r}')
    a = t.index(old); b = a + len(old); pos = 0; done = False
    for r in p.runs:
        s, e = pos, pos + len(r.text); pos = e
        if e <= a or s >= b: continue
        x = r.text; r.text = x[:max(a - s, 0)] + ('' if done else new) + x[b - s:]; done = True
bullet = lambda p: p._p.pPr is not None and p._p.pPr.numPr is not None
def groups():                              # bullet lists, keyed by the line above them
    g, head = {}, None
    for p in d.paragraphs:
        if bullet(p): g.setdefault(head, []).append(p)
        else: head = p._p
    return g
def gap(p, side):
    e = p._p.pPr.find(W + 'spacing')
    return {} if e is None else {k: v for k, v in e.attrib.items() if k.startswith(W + side)}
gaps = {h: (gap(b[0], 'before'), gap(b[-1], 'after'), [p._p for p in b]) for h, b in groups().items()}
# resolve every anchor first, so earlier edits cannot break later ones
todo = [(o, one(o['at']), one(o['after']) if o['op'] == 'move' else None) for o in ops]
for o, p, target in sorted(todo, key=lambda t: t[0]['op'] == 'delete'):  # deletes last
    k = o['op']
    if k == 'replace': swap(p, o['old'], o['new'])
    elif k == 'delete':
        if not bullet(p): sys.exit(f'delete is for bullets only: {p.text[:60]!r}')
        p._p.getparent().remove(p._p)
    elif k == 'add':                       # new bullet after an existing one, same style
        if not bullet(p): sys.exit(f'add needs a bullet as anchor: {p.text[:60]!r}')
        n = copy.deepcopy(p._p); p._p.addnext(n)
        rs = docx.text.paragraph.Paragraph(n, p._parent).runs
        rs[0].text = o['new']
        for r in rs[1:]: n.remove(r._r)
    elif k == 'move': target._p.addnext(p._p)
    else: sys.exit('unknown op ' + k)
# keep the space above the first and below the last bullet, whichever bullets are there now
for h, b in groups().items():
    if h not in gaps or gaps[h][2] == [p._p for p in b]: continue
    for i, p in enumerate(b):
        e = p._p.pPr.get_or_add_spacing()
        for k in [k for k in e.attrib if k.startswith((W + 'before', W + 'after'))]: del e.attrib[k]
        e.set(W + 'before', '0'); e.set(W + 'after', '0')
        if i == 0: e.attrib.update(gaps[h][0])
        if i == len(b) - 1: e.attrib.update(gaps[h][1])
d.save(out)
print('Saved: ' + os.path.abspath(out))
