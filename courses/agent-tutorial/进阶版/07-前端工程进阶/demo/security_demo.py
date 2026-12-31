#!/usr/bin/env python3
"""Local defensive demo: cache headers, CORS preflight, CSP nonce, CSRF token.

Pure standard library. Only listens on 127.0.0.1.

Run:
    python3 security_demo.py --web-port 8000 --api-port 8001
Open:
    http://127.0.0.1:8000/
"""

from __future__ import annotations

import argparse
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HOST = "127.0.0.1"
SID = secrets.token_urlsafe(8)
CSRF = secrets.token_urlsafe(12)
NONCE = secrets.token_urlsafe(12)


def make_page(web: str, api: str) -> str:
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>安全演示</title>
<body data-csrf="{CSRF}"><h1>缓存 / CORS / CSP / CSRF 演示</h1>
<p>打开 DevTools Network/Console；"Disable cache" 保持未勾选。</p>
<button id="imm">immutable</button><button id="rev">no-cache+ETag</button>
<button id="me">no-store</button><button id="ok">CORS 允许</button>
<button id="no">CORS 拒绝</button><button id="csp">未授权内联脚本</button>
<button id="pt">带 token POST</button><button id="pb">无 token POST</button>
<pre id="out" aria-live="polite">日志：</pre>
<script nonce="{NONCE}">
const $ = (id) => document.getElementById(id);
const log = (s) => {{ $('out').textContent += '\\n' + s; }};
async function get(u) {{
  const r = await fetch(u, {{ cache: 'default' }});
  log(`${{u}} -> JS status ${{r.status}}, ETag=${{r.headers.get('etag') || '无'}}`);
  log('  看 Network 的 Status/Size（304、磁盘/内存缓存）');
}}
async function postApi(p) {{
  try {{
    const r = await fetch('{api}' + p, {{ method: 'POST', credentials: 'include',
      headers: {{ 'Content-Type': 'application/json', 'X-Demo': 'preflight' }}, body: '{{}}' }});
    log(`${{p}} -> HTTP ${{r.status}} ${{await r.text()}}`);
  }} catch (e) {{ log(`${{p}} -> 被浏览器拦截(${{e.name}})，原因看 Console`); }}
}}
$('imm').onclick = () => get('/cache/imm.js');
$('rev').onclick = () => get('/cache/etag.js');
$('me').onclick = () => get('/api/me');
$('ok').onclick = () => postApi('/api/data');
$('no').onclick = () => postApi('/api/denied');
$('csp').onclick = () => {{
  const s = document.createElement('script');
  s.textContent = "document.body.dataset.ran='1'";
  document.body.append(s);
  log('未授权内联脚本：' + (document.body.dataset.ran ? '执行了（检查策略）' : '被 CSP 拦截'));
}};
document.addEventListener('securitypolicyviolation', (e) => log(`CSP 拦截：${{e.violatedDirective}}`));
async function transfer(withToken) {{
  const headers = {{ 'Content-Type': 'application/json' }};
  if (withToken) headers['X-CSRF-Token'] = document.body.dataset.csrf;
  const r = await fetch('/api/transfer', {{ method: 'POST', headers, body: '{{"amount":10}}' }});
  log(`transfer ${{withToken ? '带 token' : '无 token'}} -> ${{r.status}} ${{await r.text()}}`);
}}
$('pt').onclick = () => transfer(true);
$('pb').onclick = () => transfer(false);
</script></body></html>"""


def make_handlers(web_origin: str):
    class Web(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send_body(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def authed(self):
            return (f"session={SID}" in self.headers.get("Cookie", "")
                    and self.headers.get("X-CSRF-Token") == CSRF)

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            p = urlparse(self.path).path
            if p == "/":
                csp = (f"default-src 'self'; script-src 'nonce-{NONCE}'; style-src 'self'; "
                       f"connect-src 'self' {web_origin}; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
                self.send_body(200, make_page(web_origin, web_origin).encode(), "text/html; charset=utf-8", {
                    "Content-Security-Policy": csp,
                    "Cache-Control": "no-store",
                    "Set-Cookie": f"session={SID}; Path=/; HttpOnly; SameSite=Lax",
                })
            elif p == "/cache/imm.js":
                self.send_body(200, b"window.a=1;", "text/javascript",
                               {"Cache-Control": "public, max-age=31536000, immutable"})
            elif p == "/cache/etag.js":
                etag, h = '"v1"', {"Cache-Control": "no-cache", "ETag": '"v1"'}
                if self.headers.get("If-None-Match") == etag:
                    self.send_body(304, b"", "text/javascript", h)
                else:
                    self.send_body(200, b"window.b=1;", "text/javascript", h)
            elif p == "/api/me":
                self.send_body(200, json.dumps({"time": time.time()}).encode(), "application/json",
                               {"Cache-Control": "no-store"})
            else:
                self.send_body(404, b"not found")

        def do_POST(self):
            if urlparse(self.path).path != "/api/transfer":
                return self.send_body(404, b"not found")
            origin, site = self.headers.get("Origin"), self.headers.get("Sec-Fetch-Site")
            if site == "cross-site" or (origin and origin != web_origin) or not self.authed():
                return self.send_body(403, b'{"ok":false,"reason":"origin/cookie/csrf"}', "application/json")
            n = min(int(self.headers.get("Content-Length", "0") or 0), 4096)
            try:
                amount = int(json.loads(self.rfile.read(n) or b"{}").get("amount", 0))
            except Exception:
                return self.send_body(400, b'{"ok":false,"reason":"invalid json"}', "application/json")
            if not 0 < amount <= 1000:
                return self.send_body(400, b'{"ok":false,"reason":"amount"}', "application/json")
            self.send_body(200, json.dumps({"ok": True, "moved": amount}).encode(), "application/json",
                           {"Cache-Control": "no-store"})

    return Web


def make_api_handlers(web_origin: str):
    class Api(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def cors(self):
            if self.headers.get("Origin") != web_origin:
                return False
            self.send_header("Access-Control-Allow-Origin", web_origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Vary", "Origin")
            return True

        def do_OPTIONS(self):
            p = urlparse(self.path).path
            self.send_response(204)
            self.send_header("Content-Length", "0")
            if p == "/api/data" and self.cors():
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Demo")
                self.send_header("Access-Control-Max-Age", "600")
            self.end_headers()

        def do_POST(self):
            n = min(int(self.headers.get("Content-Length", "0") or 0), 4096)
            raw = self.rfile.read(n) if n else b"{}"
            p = urlparse(self.path).path
            allowed = p == "/api/data" and self.headers.get("Origin") == web_origin
            body = json.dumps({
                "ok": allowed,
                "cookieSeen": "session=" in self.headers.get("Cookie", ""),
                "origin": self.headers.get("Origin"),
                "got": json.loads(raw or b"{}"),
            }).encode()
            self.send_response(200 if allowed else 403)
            if allowed:
                self.cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Api


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--web-port", type=int, default=8000)
    parser.add_argument("--api-port", type=int, default=8001)
    args = parser.parse_args()
    web_origin = f"http://{HOST}:{args.web_port}"
    web = ThreadingHTTPServer((HOST, args.web_port), make_handlers(web_origin))
    api = ThreadingHTTPServer((HOST, args.api_port), make_api_handlers(web_origin))
    for s in (web, api):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    print(f"Open {web_origin}/  (API: http://{HOST}:{args.api_port}); Ctrl+C to stop")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        for s in (web, api):
            s.shutdown()
            s.server_close()


if __name__ == "__main__":
    main()
