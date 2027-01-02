"""Serves the site locally and opens it in a real browser. Requests to other websites are blocked."""
import functools
import http.server
import pathlib
import re
import subprocess
import threading

import pytest
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent


def site_headers():
    """The `/*` rules in _headers, so security rules are tested too (empty when a site has no _headers)."""
    f = ROOT / '_headers'
    if not f.exists():
        return []
    block = re.search(r'^/\*\n((?:  .+\n)+)', f.read_text(encoding='utf-8'), re.M)[1]
    return [line.strip().split(': ', 1) for line in block.splitlines() if 'Strict-Transport' not in line]


def pages():
    files = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '--cached', '--others', '--exclude-standard', '*.html'], text=True).split()
    return sorted(f for f in files if not f.startswith(('src/', 'google', 'tests/')))


class Handler(http.server.SimpleHTTPRequestHandler):
    extra = site_headers()

    def log_message(self, *args):
        pass

    def end_headers(self):
        for k, v in self.extra:
            self.send_header(k, v)
        super().end_headers()


@pytest.fixture(scope='session')
def base():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield 'http://127.0.0.1:%d/' % srv.server_address[1]
    srv.shutdown()


@pytest.fixture(scope='session')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def open_page(browser, base):
    """open_page(path, width) -> page; the test fails if the page had script errors or missing files."""
    contexts, problems = [], []

    def go(path='', width=1366, height=800, **kw):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, **kw)
        contexts.append(ctx)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith((base, 'data:', 'blob:')) else r.abort())
        page = ctx.new_page()
        page.on('pageerror', lambda e: problems.append('script error: %s' % e))
        page.on('response', lambda r: problems.append('%s %s' % (r.status, r.url)) if r.status >= 400 else None)
        page.on('console', lambda m: problems.append(m.text) if 'Content Security Policy' in m.text else None)
        page.goto(base + path)
        return page

    yield go
    for c in contexts:
        c.close()
    assert not problems, problems
