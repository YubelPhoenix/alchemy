#!/usr/bin/env python3
"""Forge panel: a local browser page for Townforge and Dunforge (Windows: forge-panel.bat).

    python3 forge_panel.py [--port N]

Serves 127.0.0.1 only, with a session token, like the collision editor (tools/qa/collision/server.py).
From the page: pick a town or dungeon description, edit it (seed, size, districts, rooms...), preview the
exterior or a floor, generate the specs into a folder, run forge_qa on them, rebuild one district of a
built map (`--only`), and show the integration plan's diff. Applying a plan stays a command
(`integrate.py apply`), because it writes the game's tables and is journaled for rollback.
"""
import argparse, base64, io, json, secrets, sys, tempfile, webbrowser  # noqa: E401
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab, townforge, dunforge, forge_qa  # noqa: E402


def png(b, scale=1):
    im = mapfab.render(b, sections=True, scale=scale); buf = io.BytesIO(); im.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def act(body):
    kind, desc = body['kind'], body['desc']; seed = body.get('seed')
    if body['action'] == 'preview':
        if kind == 'town':
            spec = townforge.Plan(desc, seed).build().exterior_spec()
        else:
            g = dunforge.Dungeon(desc, seed); g.floor_npcs = [g.floor_spec(k)[1] for k in range(len(g.floors))]
            spec = g.floor_spec(int(body.get('floor', 1)) - 1)[0]
        b = mapfab.Builder(spec); b.build()
        return dict(image=png(b), warnings=b.warnings, composite=mapfab.composite_budget(b), spec=spec['id'])
    if body['action'] == 'generate':
        out = Path(body['out']); out.mkdir(parents=True, exist_ok=True)
        if kind == 'town':
            p, ext, ints, plan = townforge.generate(desc, out, seed); files = [ext['id']] + [s['id'] for s in ints]; rep = None
        else:
            g, specs, plan, rep = dunforge.generate(desc, out, seed); files = [s['id'] for s in specs]
        return dict(out=str(out), specs=files, plan=f'{desc["id"]}_plan.json', dungeon_report=rep)
    if body['action'] == 'qa':
        out = Path(body['out']); maps = []
        for p in sorted(out.glob('*.json')):
            s = json.loads(p.read_text())
            if 'sections' in s:
                maps.append(forge_qa.qa_spec(s))
        return dict(maps=[dict(spec=m['spec'], status=m['status'], failed=[k for k, v in m['checks'].items() if v.get('status') != 'passed'])
                          for m in maps], flags=forge_qa.qa_flags())
    if body['action'] == 'rebuild':
        spec = json.loads(Path(body['spec']).read_text()); out = Path(body['built'])
        b = mapfab.Builder(spec, mapfab.read_tables(out), out); b.build(); mapfab.write_output(spec, b, out, body.get('only') or None)
        r, _ = mapfab.check(spec, out); return dict(check=r['summary'], image=png(b))
    if body['action'] == 'plan':
        import integrate
        plan, stage, rows = integrate.build_stage(body['plan'])
        return dict(diff=stage.diff()[:200000], files=sorted(stage.changed()), rows=rows)
    raise mapfab.FabError(f'unknown action {body["action"]}')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--port', type=int, default=0); a = ap.parse_args(argv)
    token = secrets.token_urlsafe(24); page = (HERE / 'forge_panel.html').read_bytes()
    examples = {p.name: json.loads(p.read_text()) for p in sorted((HERE / 'specs').glob('*.json'))
                if p.name.startswith(('town_', 'dungeon_'))}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def send(self, body, kind='application/json', st=200):
            if not isinstance(body, bytes):
                body = json.dumps(body, default=list).encode()
            self.send_response(st); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

        def handle_any(self, post):
            try:
                if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
                    return self.send({'error': 'bad host'}, st=403)
                u = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
                if q.get('token') != token:
                    return self.send({'error': 'bad token'}, st=403)
                if u.path == '/':
                    return self.send(page, 'text/html; charset=utf-8')
                if u.path == '/api/examples':
                    return self.send(dict(examples=examples, workdir=str(Path(tempfile.gettempdir()) / 'forge')))
                if u.path == '/api/act' and post:
                    return self.send(act(json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send({'error': 'unknown route'}, st=404)
            except (SystemExit, Exception) as e:
                self.send({'error': f'{type(e).__name__}: {e}'}, st=409)

        def do_GET(self):
            self.handle_any(False)

        def do_POST(self):
            self.handle_any(True)
    with ThreadingHTTPServer(('127.0.0.1', a.port), H) as s:
        url = f'http://127.0.0.1:{s.server_port}/?token={token}'
        print('Forge panel:', url, '\nPreview, generate, QA and plan only; apply with integrate.py. Ctrl+C stops.', flush=True)
        try:
            webbrowser.open(url)
        except Exception:
            pass
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
