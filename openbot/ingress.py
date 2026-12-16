"""Small Home Assistant Ingress frontend for OpenBot's local control socket."""
import http.client
import json
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

SUPERVISOR = '172.30.32.2'
CONTROL = '/run/openbot/control.sock'
PAGE = Path(__file__).with_name('index.html').read_bytes()
STARTED = time.monotonic()
VERSION = next(line.split('"')[1] for line in Path(__file__).with_name('config.yaml').read_text().splitlines()
               if line.startswith('version:'))
lock = threading.Lock()
pending = None
last_send = -60.0


class Control(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(self.timeout)
        self.sock.connect(CONTROL)


def call(path, **fields):
    conn = Control('openbot', timeout=40)
    try:
        conn.request('POST' if fields else 'GET', '/v1/' + path,
                     urlencode(fields) if fields else None,
                     {'Content-Type': 'application/x-www-form-urlencoded'})
        response = conn.getresponse()
        data = response.read(65536).decode()
        if response.status != 200:
            raise ValueError('Request rejected')
        return dict(line.split('=', 1) for line in data.splitlines() if '=' in line)
    finally:
        conn.close()


def state_of(result):
    account = result.get('account')
    if account == 'signed_in':
        return 'online' if result.get('server') == 'online' else 'connected'
    if account in ('signed_out', 'code_sent'):
        return 'login'
    return 'waiting'


def dashboard():
    result = call('status')
    details = {'state': state_of(result), 'version': VERSION,
               'uptime': int(time.monotonic() - STARTED)}
    for key in ('memory_limit', 'memory_available'):
        value = result.get(key, '')
        if value.isascii() and value.isdigit() and len(value) <= 19:
            details[key] = int(value) // 1048576
    return details


def login(path, data):
    global pending, last_send
    now = time.monotonic()
    if state_of(call('status')) != 'login':
        return 409, {}
    if path == '/start':
        email = data.get('email')
        if not isinstance(email, str) or not 3 <= len(email) <= 254 or '@' not in email:
            return 400, {}
        if now - last_send < 30:
            return 429, {}
        last_send = now
        challenge = call('login/start', email=email.strip()).get('challenge')
        if not challenge:
            return 502, {}
        token = secrets.token_hex(24)
        pending = [token, challenge, now + 600, 3]
        return 200, {'token': token}
    code = data.get('code')
    if not isinstance(code, str) or not 1 <= len(code) <= 128:
        return 400, {}
    if not pending or pending[0] != data.get('token') or pending[2] < now or not pending[3]:
        return 410, {}
    pending[3] -= 1
    call('login/verify', challenge=pending[1], code=code.strip())
    pending = None
    return 200, {}


class Gateway(ThreadingHTTPServer):
    def verify_request(self, request, client_address):
        return client_address[0] == SUPERVISOR

    def handle_error(self, request, client_address):
        print('Ingress request interrupted', flush=True)


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        pass  # Never persist URLs, credentials or control responses.

    def reply(self, code, payload):
        page = isinstance(payload, bytes)
        body = payload if page else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'text/html; charset=utf-8' if page else 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy',
                         "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                         "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'")
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.partition('?')[0]
        if path == '/':
            return self.reply(200, PAGE)
        if path != '/status':
            return self.reply(404, {})
        try:
            self.reply(200, dashboard())
        except (OSError, http.client.HTTPException, ValueError):
            self.reply(503, {})

    def do_POST(self):
        if self.path not in ('/start', '/verify'):
            return self.reply(404, {})
        if (self.headers.get('X-OpenBot-Setup') != '1' or
                self.headers.get_content_type() != 'application/json' or
                self.headers.get('Sec-Fetch-Site', 'same-origin') != 'same-origin' or
                'Transfer-Encoding' in self.headers):
            return self.reply(403, {})
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 2048:
                return self.reply(413, {})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                return self.reply(400, {})
            with lock:
                code, payload = login(self.path, data)
        except (ValueError, RecursionError):
            return self.reply(400, {})
        except (OSError, http.client.HTTPException):
            return self.reply(503, {})
        self.reply(code, payload)


if __name__ == '__main__':
    with Gateway(('0.0.0.0', 8099), Handler) as server:
        print('OpenBot setup ready via Home Assistant Ingress', flush=True)
        server.serve_forever()
