"""Standard-library HTTP transport. No automatic redirects or retries."""
import json
import os
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlencode
from urllib.error import HTTPError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Response:
    def __init__(self, status, body):
        self.status_code = status
        self.text = body.decode('utf-8', errors='replace')
    def json(self):
        try:
            return json.loads(self.text)
        except ValueError as exc:
            raise RuntimeError(f'HTTP {self.status_code}: expected JSON; received non-JSON response') from exc

def request(method, url, headers=None, params=None, data=None):
    if params:
        url += ('&' if '?' in url else '?') + urlencode(params)
    if isinstance(data, str):
        data = data.encode('utf-8')
    if method == 'POST' and os.environ.get('KCEX_ENABLE_LIVE_ORDERS') != '1':
        print('[DRY RUN] Order not submitted:', data.decode('utf-8') if data else '')
        return Response(200, b'{"code":0,"msg":"DRY RUN ONLY - no order submitted"}')
    req = Request(url, data=data, headers=headers or {}, method=method)
    try:
        with build_opener(NoRedirect()).open(req, timeout=15) as res:
            return Response(res.status, res.read())
    except HTTPError as exc:
        raise RuntimeError(f'HTTP {exc.code}: request rejected; stopping without retry') from exc

def get(url, **kwargs):
    return request('GET', url, **kwargs)

def post(url, **kwargs):
    return request('POST', url, **kwargs)
