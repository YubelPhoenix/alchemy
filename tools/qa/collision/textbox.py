"""textbox - native-rules dialogue box previewer/linter (STATIC). READ-ONLY: never edits en.po.
  ashcol.py textbox --ids 11970-11985 | --ctx 'MsgAlderwatch.*' [--po games/tbs/text/en.po] [--png out.png] [--json out.json] [--max-cols 27 --max-rows 3]
Rules checked (same as tools/dark_story/check_weyard_layout.py plus pixel widths from games/tbs/src/graphics/font/text.tsv):
  T1 rows>max-rows   T2 columns>max-cols   T3 unknown control code   T4 widow page (last page one short line)   T5 page ends without terminal punctuation
  T6 line pixel width over the box budget (--max-px, default = 27 widest-digit columns)
  T7 excessive native word justification (legacy policy); T8 avoidable intra-sentence line break (review)
  T9 excessive native window width (plain prose); T10 blank internal line (review)
Rendering uses the real font sheet (text.png, 16x16 cells, advance widths from text.tsv); the box frame is schematic, glyph metrics are native."""
import re, sys, json, argparse
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
KNOWN = re.compile(r'\{(?:end_wait|end_now|end_keep|actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?|text_effect:\d+|reset_text_style|page_break)\}')
CTRL = re.compile(r'\{[^{}]+\}'); NAMES = re.compile(r'\{(?:actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?)\}')

def font(root):
    t = Path(root, 'games/tbs/src/graphics/font/text.tsv').read_text().splitlines(); w = {}
    for l in t:
        p = l.split('\t')
        if len(p) == 2 and re.fullmatch(r'[0-9a-f]{2}', p[0]): w[int(p[0], 16)] = int(p[1], 16)
    return w, Image.open(Path(root, 'games/tbs/src/graphics/font/text.png')).convert('L')

def entries(po):
    for e in re.split(r'\n\s*\n', po):
        m = re.search(r'^msgctxt "([^"]*)"\nmsgid "(\d+)"', e, re.M)
        if not m: continue
        lines = e.splitlines(); st = next((i for i, l in enumerate(lines) if l.startswith('msgstr ')), None)
        if st is None: continue
        enc = [lines[st][7:]] + [l for l in lines[st + 1:] if l.startswith('"')] if lines[st][7:] else [l for l in lines[st + 1:] if l.startswith('"')]
        yield m[1], int(m[2]), ''.join(p[1:-1] for p in enc if p.startswith('"'))

STYLE_REVIEW = {'T4', 'T5', 'T7', 'T8', 'T10'}
PLAIN_CONTROLS = re.compile(r'\{(?:end_wait|end_now|end_keep|page_break)\}')

def native_line_width(line, W):
    # Text_MeasureDecoded uses five pixels for a space, not its sheet width.
    return sum(5 if c == ' ' else W.get(ord(c), 8) for c in line)

def native_spacing(lines, W, policy='capped'):
    widths = [native_line_width(line, W) for line in lines]
    tiles = (max(widths, default=0) + 19) >> 3
    inner = tiles * 8 - 20  # two frame tiles plus four pixels margin
    gaps = []
    for line, width in zip(lines, widths):
        spaces = line.count(' ')
        gap = (max(0, inner - width) << 8) // spaces if spaces else 0
        ceiling = 0x200 if policy == 'capped' else 0xc00
        if gap > ceiling: gap = 0x200
        gaps.append(gap)
    return dict(widths_px=widths, window_tiles=tiles, extra_gap_256=gaps,
                policy=policy)

def analyse(ctx, mid, raw, W, maxc, maxr, maxpx, spacing_policy='capped'):
    res = dict(ctx=ctx, id=mid, pages=[], findings=[], page_metrics=[])
    plain = '{' not in PLAIN_CONTROLS.sub('', raw) and '}' not in PLAIN_CONTROLS.sub('', raw)
    pages = raw.split('{page_break}')
    for pn, pg in enumerate(pages, 1):
        lines = pg.split(r'\n'); vis = []
        for ln, l in enumerate(lines, 1):
            bad = [t for t in CTRL.findall(l) if not KNOWN.fullmatch(t)]
            if bad: res['findings'].append(dict(rule='T3', page=pn, line=ln, why=f'unsupported control {bad}'))
            v = CTRL.sub('', NAMES.sub('XXXXXXXX', l)).replace(r'\"', '"').replace(r'\\', '\\'); vis.append(v)
            if len(v) > maxc: res['findings'].append(dict(rule='T2', page=pn, line=ln, why=f'{len(v)} columns > {maxc}'))
            px = native_line_width(v, W)
            if px > maxpx: res['findings'].append(dict(rule='T6', page=pn, line=ln, why=f'{px}px > {maxpx}px'))
        if len(lines) > maxr: res['findings'].append(dict(rule='T1', page=pn, why=f'{len(lines)} rows > {maxr}'))
        if pn == len(pages) and len(pages) > 1 and len([x for x in vis if x.strip()]) == 1 and len(next(x for x in vis if x.strip()).strip()) <= 10: res['findings'].append(dict(rule='T4', page=pn, why='widow: last page is a single short line'))
        if pn < len(pages) and vis and vis[-1].rstrip() and vis[-1].rstrip()[-1] not in '.!?…"\')—-,;:': res['findings'].append(dict(rule='T5', page=pn, why=f'page ends mid-sentence: ...{vis[-1][-20:]}'))
        metrics = native_spacing(vis, W, spacing_policy) if plain else None
        res['page_metrics'].append(metrics)
        if metrics:
            if metrics['window_tiles'] > 30:
                res['findings'].append(dict(rule='T9', page=pn, why='plain message requires more than 30 screen tiles'))
            for i, gap in enumerate(metrics['extra_gap_256'], 1):
                if gap > 0x200:
                    res['findings'].append(dict(rule='T7', page=pn, line=i, why=f'native word gap adds {gap/256:.2f}px'))
            for i, (left, right) in enumerate(zip(vis, vis[1:]), 1):
                joined = left + ' ' + right
                if left.strip() and right.strip() and not left.rstrip().endswith(('.', '!', '?', ':', ';', '…')) and len(joined) <= maxc and native_line_width(joined, W) <= maxpx:
                    res['findings'].append(dict(rule='T8', page=pn, line=i, why='adjacent prose lines fit together; review unnecessary break'))
            if len(vis) > 1 and any(not line.strip() for line in vis):
                res['findings'].append(dict(rule='T10', page=pn, why='blank line within plain message page'))
        res['pages'].append(vis)
    return res

def render(results, W, sheet, path):
    pad = 8; H = 16; boxw = 27 * 9 + 2 * pad; im_h = sum(len(p) * H + 2 * pad + 6 for r in results for p in r['pages']) + 14 * len(results) + 4
    im = Image.new('RGB', (boxw + 4, max(im_h, 20)), (24, 24, 40)); d = ImageDraw.Draw(im); y = 2
    for r in results:
        d.text((2, y), f"{r['ctx']} ({r['id']}) " + ('FINDINGS ' + ','.join(sorted({f['rule'] for f in r['findings']})) if r['findings'] else 'ok'), fill=(255, 220, 120)); y += 12
        for pg, metrics in zip(r['pages'], r['page_metrics']):
            actual_w = max(24, metrics['window_tiles'] * 8) if metrics else boxw
            hh = len(pg) * H + 2 * pad; d.rectangle([2, y, actual_w + 2, y + hh], fill=(16, 24, 96), outline=(230, 230, 230), width=2); ty = y + pad
            for li, l in enumerate(pg):
                x = (2 + pad) << 8
                extra = metrics['extra_gap_256'][li] if metrics else 0
                for c in l:
                    o = ord(c) - 0x20
                    if 0 <= o < (sheet.height // 16) * (sheet.width // 16):
                        g = sheet.crop(((o % 16) * 16, (o // 16) * 16, (o % 16) * 16 + 16, (o // 16) * 16 + 16)); im.paste((255, 255, 255), (x >> 8, ty), g.point(lambda v: 255 if v > 0 else 0))
                    x += (native_line_width(c, W) << 8) + (extra if c == ' ' else 0)
                ty += H
            y += hh + 6
    im.save(path)

def main(argv=None):
    ap = argparse.ArgumentParser(prog='textbox'); ap.add_argument('--po', default=None); ap.add_argument('--ids'); ap.add_argument('--ctx'); ap.add_argument('--png'); ap.add_argument('--json')
    ap.add_argument('--max-cols', type=int, default=27); ap.add_argument('--max-rows', type=int, default=3); ap.add_argument('--max-px'); ap.add_argument('--spacing-policy', choices=['legacy', 'capped'], default='capped'); ap.add_argument('--root'); ap.add_argument('--strict', action='store_true')
    a = ap.parse_args(argv); root = core._find_root(a.root); po = Path(a.po or root / 'games/tbs/text/en.po').read_text(encoding='utf-8'); W, sheet = font(root)
    maxpx = int(a.max_px) if a.max_px else a.max_cols * W.get(ord('0'), 8)
    ids = set()
    for part in (a.ids or '').split(','):
        if part: lo, _, hi = part.partition('-'); ids |= set(range(int(lo), int(hi or lo) + 1))
    rx = re.compile(a.ctx) if a.ctx else None; res = []
    for ctx, mid, raw in entries(po):
        if (ids and mid in ids) or (rx and rx.fullmatch(ctx)): res.append(analyse(ctx, mid, raw, W, a.max_cols, a.max_rows, maxpx, a.spacing_policy))
    nf = sum(1 for r in res for f in r['findings'] if f['rule'] not in STYLE_REVIEW)   # T4/T5 are style warnings, not failures
    review = sum(1 for r in res for f in r['findings'] if f['rule'] in STYLE_REVIEW)
    print(f'{len(res)} message(s), {sum(len(r["pages"]) for r in res)} page(s), {nf} hard finding(s), {review} presentation review finding(s) | evidence=STATIC native-rule + native-font-metric preview (not an emulator screenshot)')
    for r in res:
        for f in r['findings']: print(f"  [{f['rule']}] {r['ctx']} ({r['id']}) page {f.get('page')} {f['why']}")
    if a.png: render(res, W, sheet, a.png)
    if a.json: Path(a.json).write_text(json.dumps(res, indent=1))
    # An empty selection never certifies textbox presentation.
    if a.strict and not res: print('No messages selected; no textbox evidence')
    if a.strict and (nf or not res): return 1
    if a.strict and (review or any(m is None for r in res for m in r['page_metrics'])): return 2
    return 0
if __name__ == '__main__': sys.exit(main())
