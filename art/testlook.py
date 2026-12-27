"""Проверка способностей и ударов картинками из настоящей страницы.
1) собрать свою страницу, не трогая общую:  PAGE_OUT=<папка>/<имя>.html python -B app.py
2) запустить один раз:  python -B testlook.py <папка>      -> http://localhost:8795/<имя>.html
3) в браузере выполнить код:  await fetch('/testlook.js').then(r=>r.text()).then(t=>(0,eval)(t))   и пользоваться look.* (описание в testlook.js)
Картинки ложатся в <папка>/out/<имя картинки>.png"""
import http.server, base64, sys, functools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = Path(sys.argv[1]).resolve(); (ROOT / 'out').mkdir(parents=True, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(s):
        if s.path.startswith('/testlook.js'):
            b = (HERE / 'testlook.js').read_bytes(); s.send_response(200); s.send_header('Content-Type', 'text/javascript; charset=utf-8'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
        else: super().do_GET()
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
    def do_POST(s):
        n = ''.join(c for c in s.path.split('/')[-1] if c.isalnum() or c in '_-') or 'x'; b = s.rfile.read(int(s.headers['Content-Length'])).decode()
        (ROOT / 'out' / (n + '.png')).write_bytes(base64.b64decode(b.split(',')[1])); s.send_response(204); s.end_headers()
    def log_message(s, *a): pass
if __name__ == '__main__': http.server.ThreadingHTTPServer(('127.0.0.1', 8795), functools.partial(H, directory=str(ROOT))).serve_forever()
