"""Integration test with a fake OpenBot Unix socket. Pass --browser for browser coverage."""
import json
import sys
import socketserver
import tempfile
import threading
import urllib.parse
from pathlib import Path
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'openbot'))
import ingress

account = 'signed_out'


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        assert self.path == '/v1/status'
        self.answer(f'account={account}\nserver=online\nemail=private@example.org\nmemory_available=1073741824\nmemory_limit=4294967296')

    def do_POST(self):
        global account
        data = urllib.parse.parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode())
        if self.path == '/v1/login/start':
            assert data == {'email': ['test+ha@example.org']}
            account = 'code_sent'
            self.answer('challenge=private-challenge')
        else:
            assert self.path == '/v1/login/verify'
            assert data['challenge'] == ['private-challenge']
            if data['code'] != ['001234']:
                return self.answer('error=invalid', 400)
            account = 'signed_in'
            self.answer('email=private@example.org\nmemory_available=1073741824\nmemory_limit=4294967296')

    def answer(self, text, code=200):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(text.encode())


def request(path, data=None, headers=None):
    client = HTTPConnection('127.0.0.1', port, timeout=3)
    client.request('POST' if data else 'GET', path, json.dumps(data) if data else None,
                   headers or {'Content-Type': 'application/json', 'X-OpenBot-Setup': '1'})
    r = client.getresponse()
    return r.status, r.read()


with tempfile.TemporaryDirectory() as tmp:
    ingress.CONTROL = tmp + '/socket'
    with socketserver.UnixStreamServer(ingress.CONTROL, Fake) as fake, ingress.Gateway(('127.0.0.1', 0), ingress.Handler) as gateway:
        port = gateway.server_port
        for service in (fake, gateway):
            threading.Thread(target=service.serve_forever, daemon=True).start()
        try:
            request('/', headers={'X-Forwarded-For': ingress.SUPERVISOR})
            raise AssertionError('direct access allowed')
        except (HTTPException, OSError):
            pass
        ingress.SUPERVISOR = '127.0.0.1'
        result = json.loads(request('/status')[1])
        assert result == dict(state='login', version=ingress.VERSION, uptime=result['uptime'],
                              memory_available=1024, memory_limit=4096)
        assert request('/logout', {'a':1})[0] == 404
        assert request('/start', {'a':1}, {'Content-Type':'application/json'})[0] == 403
        email = {'email':'test+ha@example.org'}
        result = request('/start', email)
        assert result[0] == 200 and b'private' not in result[1]
        assert request('/start', email)[0] == 429
        assert request('/verify', {'code':'123', 'token':'bad'})[0] == 410
        token = json.loads(result[1])['token']
        assert request('/verify', {'code':'001234','token':token})[0] == 200
        assert request('/start', email)[0] == 409
        if '--browser' in sys.argv:
            from playwright.sync_api import sync_playwright
            account = 'signed_out'
            ingress.last_send = -60
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=__import__('shutil').which('google-chrome') or '/usr/bin/chromium')
                page = browser.new_page(viewport={'width':375, 'height':700})
                page.set_default_timeout(6000)
                page.goto(f'http://127.0.0.1:{port}/')
                page.fill('#email', email['email'])
                page.click('#login button')
                page.fill('#code','bad')
                page.click('#verify button[type=submit], #verify button:not([type])')
                page.get_by_text('Couldn’t verify', exact=False).wait_for()
                page.fill('#code','001234')
                page.click('#verify button:not([type])')
                page.get_by_text('Your server is online').wait_for()
                page.get_by_text('1.0 / 4.0 GiB').wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                browser.close()
        gateway.shutdown()
        fake.shutdown()
print('Ingress checks passed')
