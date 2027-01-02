"""The parts of the company site a visitor uses."""
import base64
import hashlib
import re
import shutil
import subprocess
import sys

import pytest
from conftest import ROOT


@pytest.mark.parametrize('path', ['', 'about/', 'services/fuel-system-design/'])
def test_phone_menu(open_page, path):
    page = open_page(path, 390, 844)
    page.click('#menu-open')
    assert page.is_visible('#menu')
    page.keyboard.press('Escape')
    assert page.is_hidden('#menu')


@pytest.mark.parametrize('button,count', [('comp', 2), ('n2', 1), ('tank', 1), ('all', 4)])
def test_project_filters(open_page, button, count):
    page = open_page('projects/')
    page.click('#f-' + button)
    assert page.locator('#plist [data-c]:visible').count() == count


def test_quote_form(open_page):
    page = open_page('contact/')
    page.click('#rfq button[type=submit]')
    assert 'Please fill' in page.inner_text('#q-status')
    page.fill('#q-name', 'Test')
    page.fill('#q-email', 'not an email')
    page.fill('#q-msg', 'Skid GA')
    page.click('#rfq button[type=submit]')
    assert 'Please fill' in page.inner_text('#q-status')
    page.fill('#q-email', 'test@example.com')
    page.click('#rfq button[type=submit]')
    assert 'email app' in page.inner_text('#q-status')


def test_old_section_links(open_page):
    page = open_page('#contact')
    page.wait_for_url('**/contact/')


def test_hero(open_page):
    page = open_page('')
    page.wait_for_selector('.hart.wire-ok')
    page.wait_for_selector('.hero3.hs-on')
    page.mouse.move(600, 400)
    for _ in range(8):
        page.mouse.wheel(0, 400)
        page.wait_for_timeout(100)
    page.wait_for_selector('.hero3.hs-r')


def test_no_outside_requests_before_text_shows():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    assert 'fonts.googleapis.com' not in html


def test_inline_script_matches_security_rule():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    inline = re.findall(r'<script>(.*?)</script>', html, re.S)
    digest = [base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() for s in inline]
    assert len(digest) == 1 and digest[0] in (ROOT / '_headers').read_text(encoding='utf-8')


def test_built_pages_are_up_to_date(tmp_path):
    copy = tmp_path / 'site'
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', 'frames', 'node_modules', '.wrangler', '__pycache__'))
    subprocess.run([sys.executable, 'tools/build_pages.py'], cwd=copy, check=True, capture_output=True)
    for f in copy.rglob('*'):
        if f.suffix in ('.html', '.css', '.js', '.svg', '.xml') or f.name == '_headers':
            rel = f.relative_to(copy)
            assert f.read_bytes() == (ROOT / rel).read_bytes(), '%s is out of date: run python tools/build_pages.py' % rel


@pytest.mark.parametrize('words', ['Emarat', 'Maser', '25+ tanks', '>25+<', 'track record', '7 fuel', '6+ y', 'API 650'])
def test_removed_claims_stay_out(words):
    """DD's decision, January 2027: these are not shown on the company site."""
    for f in [*ROOT.glob('*.html'), *ROOT.glob('*/index.html'), *ROOT.glob('services/*/index.html'), ROOT / 'src/site.html']:
        assert words.lower() not in f.read_text(encoding='utf-8').lower(), '%s in %s' % (words, f.name)


@pytest.mark.parametrize('path', ['', 'about/'])
@pytest.mark.parametrize('scroll', [0, 900])
def test_logo_never_touches_the_menu(open_page, path, scroll):
    page = open_page(path, 1366, 900, reduced_motion='reduce')
    for width in range(881, 1301, 20):
        page.set_viewport_size({'width': width, 'height': 900})
        page.evaluate('y => scrollTo(0, y)', scroll)
        page.wait_for_timeout(350)      # the logo size is animated
        gap = page.evaluate("""() => {
            const logo = [...document.querySelectorAll('.top .brand svg, .top .brand img')].filter(e => e.getClientRects().length);
            return document.querySelector('.top .nav a').getBoundingClientRect().left
                 - Math.max(...logo.map(e => e.getBoundingClientRect().right));
        }""")
        assert gap >= 4, 'logo is %d px from the menu at %d px wide' % (gap, width)


def test_phone_held_sideways_shows_the_still_hero(open_page):
    page = open_page('', 844, 390)
    page.wait_for_selector('.hart.wire-ok')
    page.wait_for_timeout(1500)
    assert page.locator('.hero3.hs-on').count() == 0
    page.set_viewport_size({'width': 390, 'height': 844})
    page.wait_for_selector('.hero3.hs-on')
