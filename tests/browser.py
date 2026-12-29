"""Shared by the browser tests. Serves a copy of the site and opens it in Chrome at phone size.

It uses the Chrome at CHROME_PATH if that's set, then an installed Google Chrome, then Playwright's own.
"""
import contextlib, datetime, functools, http.server, os, pathlib, shutil, sys, tempfile, threading, traceback
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANDROID = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36'
IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Mobile/15E148 Safari/604.1'
# makes a page think it was opened from its Home Screen icon
INSTALLED = "const m=matchMedia.bind(window);window.matchMedia=q=>q.includes('standalone')?{matches:true}:m(q)"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass


class Site:
    def __init__(self, folder, url, browser):
        self.folder, self.url, self.browser, self.errors, self.failed, self.count = folder, url, browser, [], [], 0

    def check(self, name, ok, detail=''):
        self.count += 1
        if not ok: self.failed.append(name)
        print(('  ok    ' if ok else '  FAIL  ') + name + (f'  [{detail}]' if detail != '' and not ok else ''))

    def phone(self, width=390, worker=False, installed=False, **options):
        """a new phone with nothing saved. worker=True allows offline support"""
        c = self.browser.new_context(viewport={'width': width, 'height': 844}, timezone_id='America/New_York',
                                     service_workers='allow' if worker else 'block', **options)
        c.set_default_timeout(6000)
        if installed: c.add_init_script(INSTALLED)
        if not worker: c.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
        return c

    def open(self, phone, page, date=None):
        g = phone.new_page()
        g.on('pageerror', lambda e: self.errors.append(str(e)))
        if date: g.clock.set_fixed_time(datetime.datetime.fromisoformat(date + 'T12:00:00-05:00'))
        g.goto(self.url + page)
        g.wait_for_timeout(300)
        return g

    def fits(self, g):
        """nothing runs off the side of the screen"""
        return g.evaluate('document.documentElement.scrollWidth-innerWidth') <= 0


@contextlib.contextmanager
def site():
    folder = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(ROOT, folder / 'site', ignore=shutil.ignore_patterns('.git', 'tests'))
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=folder / 'site'))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    path = os.environ.get('CHROME_PATH') or shutil.which('google-chrome')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=path, args=['--no-sandbox'])
        s = Site(folder / 'site', f'http://127.0.0.1:{server.server_port}/', browser)
        s.files = folder
        try: yield s
        finally:
            browser.close(); server.shutdown(); shutil.rmtree(folder, ignore_errors=True)


def run(tests):
    """each test gets the site. A crash in one doesn't stop the rest"""
    with site() as s:
        for t in tests:
            print('\n' + t.__doc__)
            try: t(s)
            except Exception:
                s.failed.append(t.__name__); print('  FAIL  stopped early'); traceback.print_exc(limit=-3)
        s.check('no errors on any page', not s.errors, s.errors[:3])
        print(f'\n{s.count} checks, {len(s.failed)} failed' + (': ' + ', '.join(s.failed) if s.failed else ''))
    sys.exit(1 if s.failed else 0)
