"""server - local browser collision editor (127.0.0.1 only, session token). Edits go through edit.commit (collision-only, journaled)."""
import io, json, secrets, sys, copy, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
import core, edit, sim

def main(a):
    root = core._find_root(a.root); maps = {}
    sys.path.insert(0, str(root / 'tools/qa/map_graphics')); import viewer
    names = sorted({r[0] for r in viewer.Project(str(root)).rows if r[0].startswith("Field_")})
    def get(label):
        if label not in maps: maps[label] = core.Map(root, label)
        return maps[label]
    token = secrets.token_urlsafe(24); html = Path(__file__).with_name('editor.html').read_bytes()
    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass
        def send(self, body, kind='application/json', st=200):
            if not isinstance(body, bytes): body = json.dumps(body, default=str).encode()
            self.send_response(st); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
        def handle_any(self, post):
            try:
                if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}': return self.send({'error': 'bad host'}, st=403)
                u = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
                if q.get('token') != token: return self.send({'error': 'bad token'}, st=403)
                if u.path == '/': return self.send(html, 'text/html; charset=utf-8')
                if u.path == '/api/maps': return self.send(dict(maps=names, initial=names and next((n for n in names if a.map and a.map.lower().replace('/', '_') in n.lower()), None)))
                m = get(q['map']) if 'map' in q else None
                if u.path == '/api/info': return self.send(dict(label=m.label, gx0=m.gx0, gz0=m.gz0, gx1=m.gx1, gz1=m.gz1, file=str(m.grid_path)))
                if u.path == '/api/cell':
                    gx, gz = int(q['gx']), int(q['gz']); c = m.cell(gx, gz); c['kind'] = m.kind(c); c['behaviorName'] = m.terrain.behavior_name(c['behavior'])
                    c['edges'] = {d: sim.edge(m, gx, gz, d) for d in sim.CARD}; c['evidence'] = 'STATIC'; return self.send(c)
                if u.path == '/api/overlay':
                    mm = copy.copy(m); pend = json.loads(q.get('pending', '{}')); mm.cells = list(m.cells)
                    for k, v in pend.items():
                        gx, gz = map(int, k.split(',')); p, b, s = mm.cells[gz * 128 + gx]; mm.cells[gz * 128 + gx] = (p, v, s)
                    fl = {}
                    if q.get('flag') == '1':
                        import ashcol
                        for x in ashcol.audit(m)[0]: fl[(x['gx'], x['gz'])] = (255, 140, 0) if x['cls'] in ('probable', 'confirmed') else (255, 255, 0)
                    for k in pend: gx, gz = map(int, k.split(',')); fl[(gx, gz)] = (0, 255, 255)
                    im = core.overlay(mm, float(q.get('opacity', .45)), int(q.get('scale', 3)), True, None, fl, tuple(x for x in q.get('show', '').split(',') if x))
                    b = io.BytesIO(); im.save(b, 'PNG'); return self.send(b.getvalue(), 'image/png')
                if u.path == '/api/commit' and post:
                    body = json.loads(self.rfile.read(int(self.headers['Content-Length']))); mm = core.Map(root, body['map'])
                    r = edit.commit(mm, body['edits'], bool(body.get('apply'))); maps.pop(mm.label, None); return self.send(r)
                self.send({'error': 'unknown route'}, st=404)
            except (SystemExit, Exception) as e: self.send({'error': str(e)}, st=409)
        def do_GET(self): self.handle_any(False)
        def do_POST(self): self.handle_any(True)
    with ThreadingHTTPServer(('127.0.0.1', a.port), H) as s:
        url = f'http://127.0.0.1:{s.server_port}/?token={token}'; print('Collision editor:', url, '\nWrites only behavior tokens of map.txt (journaled). Ctrl+C stops.', flush=True)
        try: webbrowser.open(url)
        except Exception: pass
        try: s.serve_forever()
        except KeyboardInterrupt: pass
