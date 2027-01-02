"""Checks that apply to every page: links, headings, image text, layout width and picture sizes."""
import pathlib
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

import pytest
from conftest import ROOT, pages

SITE = 'https://damodarengineering.com/'      # our own published address
MAX_PICTURE_KB = 250    # largest picture a phone may be sent


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.refs, self.headings, self.no_alt, self.meta = set(), [], [], [], set()
        self.feed((ROOT / path).read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            assert a['id'] not in self.ids, 'id used twice: ' + a['id']
            self.ids.add(a['id'])
        self.refs += [a[k] for k in ('href', 'src', 'poster') if a.get(k)]
        if a.get('srcset'):
            self.refs += [x.split()[0] for x in a['srcset'].split(',')]
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.headings.append(int(tag[1]))
        if tag == 'img' and 'alt' not in a:
            self.no_alt.append(a.get('src'))
        if tag == 'meta' and a.get('name'):
            self.meta.add(a['name'])


def target(page, ref):
    """(file, #part) a link points at, or None when it leaves the site."""
    if ref.startswith(SITE):
        ref = '/' + ref[len(SITE):]
        page = 'index.html'
        ref = ref.lstrip('/') or 'index.html'
    u = urlparse(ref)
    if u.scheme or u.netloc:
        return None
    if not u.path:
        return page, u.fragment
    p = pathlib.Path(u.path.lstrip('/')) if u.path.startswith('/') else pathlib.Path(page).parent / unquote(u.path)
    full = (ROOT / p).resolve()
    if full.is_dir():
        full = full / 'index.html'
    return str(full.relative_to(ROOT)), u.fragment


@pytest.mark.parametrize('path', pages())
def test_links_and_structure(path):
    page = Page(path)
    for ref in page.refs:
        t = target(path, ref)
        if t is None:
            continue
        assert (ROOT / t[0]).is_file(), 'broken link: ' + ref
        if t[1] and t[0].endswith('.html'):
            assert t[1] in Page(t[0]).ids, 'link to a missing section: ' + ref
    assert page.headings.count(1) == 1, 'a page needs exactly one h1'
    assert all(b <= a + 1 for a, b in zip(page.headings, page.headings[1:])), 'heading level skipped: %s' % page.headings
    assert not page.no_alt, 'images without alt text: %s' % page.no_alt
    assert 'viewport' in page.meta
    assert 'description' in page.meta or path == '404.html'


@pytest.mark.parametrize('path', pages())
@pytest.mark.parametrize('width', [390, 1366])
def test_opens_cleanly(open_page, path, width):
    page = open_page(path, width)
    page.wait_for_load_state('load')
    assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth'), 'page scrolls sideways'


@pytest.mark.parametrize('path', pages())
def test_pictures_are_light_on_a_phone(open_page, path):
    page = open_page(path, 390, 844, device_scale_factor=2)
    page.evaluate("""async () => {
        const all = [...document.images].filter(i => !i.closest('[hidden]'));
        all.forEach(i => { i.loading = 'eager'; });
        await Promise.all(all.map(i => i.complete || new Promise(r => { i.onload = i.onerror = r; })));
    }""")
    heavy = page.evaluate("""max => performance.getEntriesByType('resource')
        .filter(r => r.initiatorType === 'img' && r.encodedBodySize > max * 1024)
        .map(r => Math.round(r.encodedBodySize / 1024) + ' KB ' + r.name)""", MAX_PICTURE_KB)
    assert not heavy, 'too heavy for a phone, add a smaller copy with srcset: %s' % heavy
