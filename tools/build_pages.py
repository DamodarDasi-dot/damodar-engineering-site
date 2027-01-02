"""Builds every page of the site from src/site.html.

src/site.html is the master copy: the whole site as one long page (styles, header, menu,
footer, scripts and every section). It is not published. Edit it, then run from the
project root:  python tools/build_pages.py
That writes assets/site.css, assets/site.js, assets/home.js, sitemap.xml, _headers, the reverse logo files, the home page (index.html), one page
per menu item (services/, projects/, about/, capabilities/, process/, contact/) and the
service detail pages (services/<slug>/index.html).
"""
import base64, hashlib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://damodarengineering.com'
home = open(os.path.join(ROOT, 'src', 'site.html'), encoding='utf-8').read()
PAGE_IDS = ['services', 'projects', 'about', 'capabilities', 'process', 'contact']


def between(s, a, b, start=0):
    i = s.index(a, start)
    j = s.index(b, i) + len(b)
    return s[i:j]


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


# ---------- shared stylesheet: everything the home page uses, plus the service-page layout
SVC_CSS = r'''
/* service pages */
.brand .logo-img{display:block;height:46px;width:auto;max-width:calc(100vw - 112px)}
@media (min-width:881px){.brand .logo-img{height:76px;max-width:none}}
.svc-hero{position:relative;background:var(--canvas);border-bottom:1px solid var(--line);padding:calc(var(--hdr-h) + env(safe-area-inset-top,0px) + 28px) 0 clamp(40px,6vw,64px);
  background-image:linear-gradient(color-mix(in srgb,var(--line) 45%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,var(--line) 45%,transparent) 1px,transparent 1px);background-size:40px 40px}
.svc-hero-in{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,.9fr);gap:clamp(24px,4vw,48px);align-items:start}
.crumbs ol{list-style:none;margin:0 0 8px;padding:0;display:flex;flex-wrap:wrap;align-items:center;column-gap:8px;font-size:13px;color:var(--muted)}
.crumbs li{display:flex;align-items:center;gap:8px}
.crumbs li+li::before{content:"/";color:var(--line)}
.crumbs a{display:inline-flex;align-items:center;min-height:44px;color:var(--blue-ink);text-decoration:none;font-weight:600}
.crumbs a:hover{text-decoration:underline}
.svc-hero h1{font-family:var(--f-display);font-size:clamp(2rem,4.4vw,3.1rem);line-height:1.08;letter-spacing:-.03em;margin:8px 0 18px}
.svc-intro p{margin:0 0 14px;font-size:16.5px;line-height:1.65;color:var(--ink);max-width:64ch}
.svc-intro p+p{color:var(--muted)}
.svc-hero-ctas{display:flex;flex-wrap:wrap;gap:12px;margin-top:22px}
.svc-glance{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--sh-1);padding:20px;display:flex;flex-direction:column;gap:16px}
.svc-glance .svc-ic{width:64px;height:64px;padding:10px}
.svc-glance h2{font-size:15px;font-weight:700;margin:0 0 8px;font-family:var(--f-sans);letter-spacing:0}
.svc-two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.svc-list{list-style:none;margin:0;padding:0!important;display:grid;gap:10px!important}
.svc-list li{display:flex;gap:10px;align-items:flex-start;font-size:15px;color:var(--ink)}
.svc-list li::before{content:"";width:8px;height:8px;margin-top:8px;border-radius:2px;background:var(--gold);flex:none}
.svc-codes{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.svc-codes .tag{font-size:13px;padding:4px 10px}
.svc-proj{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}
.svc-steps-link{display:inline-flex;align-items:center;min-height:44px;margin-top:12px;font-weight:600;color:var(--blue-ink);text-decoration:none}
.svc-steps-link:hover{text-decoration:underline}
.cta-band{background:var(--navy-2);color:var(--on-navy);padding-block:clamp(48px,6vw,72px);border-bottom:1px solid rgba(255,255,255,.08)}
.cta-band .wrap{display:flex;flex-wrap:wrap;gap:24px;align-items:center;justify-content:space-between}
.cta-band h2{font-family:var(--f-display);font-size:clamp(1.5rem,2.8vw,2rem);color:#fff;margin-bottom:8px}
.cta-band p{margin:0;color:var(--navy-muted);max-width:56ch}
.cta-acts{display:flex;flex-wrap:wrap;gap:12px}
.cta-band .b3.secondary{color:#fff;border-color:rgba(255,255,255,.55)}
.cta-band .b3.secondary:hover{background:rgba(255,255,255,.08)}
.cta-band :focus-visible{outline-color:var(--gold)}
.rel-svc{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:20px}
.rel-svc a{display:inline-flex;align-items:center;min-height:44px;color:var(--blue-ink);font-weight:600;text-decoration:none}
.rel-svc a:hover{text-decoration:underline}
.cta-band .rel-svc a{color:var(--gold)}
.cta-band p{color:#C3C7D6}
/* service page FAQ */
.faq{display:grid;gap:10px;max-width:860px}
.faq-i{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:0 18px}
.faq-i summary{cursor:pointer;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:56px}
.faq-i summary::-webkit-details-marker{display:none}
.faq-i summary::after{content:"+";font:600 22px/1 var(--f-sans);color:var(--blue-ink);flex:none}
.faq-i[open] summary::after{content:"\2212"}
.faq-i h3{margin:0;font-size:16px;font-weight:600;font-family:var(--f-sans);letter-spacing:0}
.faq-i p{margin:0 0 16px;color:var(--muted);line-height:1.65;max-width:70ch}
@media (max-width:880px){.svc-hero-in,.svc-two{grid-template-columns:1fr}}
@media (max-width:420px){.svc-proj{grid-template-columns:1fr}}

/* one page per menu item */
.nav a[aria-current=page]{color:var(--on-navy);box-shadow:inset 0 -2px 0 var(--gold)}
.menu-links a[aria-current=page]{color:var(--blue-ink)}
.page-hero{position:relative;background:var(--canvas);border-bottom:1px solid var(--line);padding:calc(var(--hdr-h) + env(safe-area-inset-top,0px) + 28px) 0 clamp(36px,5vw,56px);
  background-image:linear-gradient(color-mix(in srgb,var(--line) 45%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,var(--line) 45%,transparent) 1px,transparent 1px);background-size:40px 40px}
.page-hero h1{font-family:var(--f-display);font-size:clamp(2rem,4.4vw,3.1rem);line-height:1.08;letter-spacing:-.03em;margin:8px 0 14px}
.page-hero p{margin:0 0 10px;font-size:16.5px;line-height:1.65;color:var(--muted);max-width:64ch}
.page-hero + section.band{padding-top:clamp(40px,5vw,64px)}
.explore a.card{text-decoration:none;color:inherit;transition:border-color .15s,transform .15s}
.explore a.card:hover{border-color:var(--blue-ink);transform:translateY(-2px)}
.explore .card-body p{margin:0;color:var(--muted);line-height:1.6}
.explore .ex-go{margin-top:auto;padding-top:8px;font-weight:600;color:var(--blue-ink)}
'''
style = between(home, '<style>', '</style>')[len('<style>'):-len('</style>')]
write('assets/site.css', (style.strip() + '\n' + SVC_CSS.lstrip()).replace('url(images/', 'url(/images/'))

# ---------- reverse logo files (navy background) from the header lockup
tag_svg = between(home, '<svg class="logo logo-tag"', '</svg>')
fills = {'lg-gold': '#D9A04A', 'lg-name': '#FFFFFF', 'lg-sub': '#C9D1DB', 'lg-div': '#3A3C5C'}
rev = tag_svg.replace('<svg class="logo logo-tag"', '<svg xmlns="http://www.w3.org/2000/svg"').replace(' aria-hidden="true"', '')
for c, f in fills.items():
    rev = rev.replace('class="%s"' % c, 'fill="%s"' % f)
rev = re.sub(r' id="lg-[a-z]+"', '', rev)
write('images/logo-reverse-tag.svg', rev + '\n')
compact = re.sub(r'<rect fill="#D9A04A" x="(0|519\.0)" y="145\.5"[^>]*/>', '', rev)
compact = re.sub(r'<path fill="#FFFFFF" transform="translate\(55\.0,153\.1\)" d="[^"]*"/>', '', compact)
compact = compact.replace('<g transform="translate(323.3,40)">', '<g transform="translate(323.3,58.5)">')
assert compact.count('<rect') == 1 and compact != rev
write('images/logo-reverse.svg', compact + '\n')

# ---------- page chrome copied from the home page, with links pointed back at it
def relink(html, top=True):
    """Point links at the menu sections to their own pages."""
    if top:
        html = html.replace('href="#top"', 'href="/"')
    for k in PAGE_IDS:
        html = html.replace('href="#%s"' % k, 'href="/%s/"' % k)
    html = html.replace('href="#why"', 'href="/about/#why"').replace('href="#codes"', 'href="/capabilities/#codes"')
    assert not re.search(r'href="#(%s|why|codes)"' % '|'.join(PAGE_IDS), html)
    return html

LOGO = ('<picture><source media="(min-width: 881px)" srcset="/images/logo-reverse-tag.svg">'
        '<img class="logo-img" src="/images/logo-reverse.svg" alt="" width="851" height="173"></picture>')
header = between(home, '<header class="top">', '</header>')
brand = between(header, '<a class="brand"', '</a>')
header = relink(header.replace(brand, '<a class="brand" href="#top" aria-label="Damodar Engineering Design home">' + LOGO + '</a>'))
sprite = between(home, '<svg class="sprite"', '</defs></svg>')
menu = relink(between(home, '<div class="menu-backdrop"', '</aside>'))
fabs = relink(between(home, '<a class="fab-quote"', '</button>', home.index('</aside>')))
footer = between(home, '<footer>', '</footer>')
flogo = between(footer, '<svg class="logo f-logo"', '</svg>')
footer = relink(footer.replace(flogo, '<img class="f-logo" src="/images/logo-reverse.svg" alt="" width="851" height="173">'))
js_main = between(home, "(function(){\n  var btns=document.querySelectorAll('.filters button')", '\n})();')
js_menu = between(home, "(function(){\n  var hdr=document.querySelector('.top')", '\n})();')
js_fab = between(home, '(function(){\n  // phones: floating', '\n})();')
assert '.svc-hero-ctas' in js_fab and 'if(form) form.addEventListener' in js_main
SHARED_JS = [js_main, js_menu, js_fab]
write('assets/site.js', '\n\n'.join(SHARED_JS) + '\n')
fonts = between(home, '<link rel="preload" href="/assets/fonts/inter.woff2"', 'manrope.woff2" as="font" type="font/woff2" crossorigin>')

LD = '<script type="application/ld+json">%s</script>\n'


def page_head(title, desc, url, extra=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Damodar Engineering Design">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/images/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Damodar Engineering Design logo on navy: skid, package and pressure vessel design, Sharjah, UAE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE}/images/og-image.png">
<meta name="theme-color" content="#191A35">
<link rel="icon" href="/images/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="/images/logo-icon.svg">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
{extra}{fonts}
<link rel="stylesheet" href="/assets/site.css">
</head>'''


def cta_band(extra=''):
    """The closing 'Discuss your scope' band; extra goes under its paragraph."""
    return f'''<section class="cta-band" aria-labelledby="cta-title">
  <div class="wrap">
    <div><h2 id="cta-title">Discuss your scope</h2><p>Send your spec or tender and I reply within one working day. NDAs are available for confidential drawings.</p>{extra}</div>
    <div class="cta-acts"><a class="b3 primary" href="/contact/">Request a quote</a><a class="b3 secondary" href="tel:+971509633421">Call +971 50 963 3421</a></div>
  </div>
</section>'''


def plain(t):
    """Visible text only, for structured data and length checks."""
    return re.sub(r'<[^>]+>', '', t).replace('&amp;', '&')


def mark(html, k):
    """Highlight the menu item of the page being viewed."""
    return html.replace('<a href="/%s/">' % k, '<a href="/%s/" aria-current="page">' % k)


# ---------- facts reused from the home page
def project(ref):
    found = [a for a in re.findall(r'<article class="card" data-c="[a-z0-9]+">.*?</article>', home, re.S)
             if '<span class="eyebrow">Ref ' + ref + '</span>' in a]
    assert len(found) == 1, ref
    art = re.sub(r'^<article class="card" data-c="[a-z0-9]+">\s*(<!--.*?-->)?', '', found[0], flags=re.S)[:-len('</article>')]
    link = '<a href="/projects/">All project experience →</a>'
    if '<div class="card-foot code"><span class="status">' in art:
        art = art[:art.rindex('</div>')] + link + '</div>'
    else:
        art += '<div class="card-foot code">' + link + '</div>'
    return '<article class="card">' + art + '</article>'

stages = re.findall(r'<li><div class="pipe-st"><span class="pipe-n code">\d+</span><h3>(.*?)</h3></div><dl>.*?<dt class="code">Engineering activity</dt><dd>(.*?)</dd>', home)
assert len(stages) == 7, len(stages)
DISCLAIMER = 'Applicable codes depend on the project specification and agreed scope; listing a code does not imply certification.'
assert DISCLAIMER in home

PAGES = [
 dict(slug='compressor-package-design', icon='i-comp', crumb='Compressor package design',
      title='Compressor Package Design UAE | Damodar Engineering Design',
      desc='Compressor package design support for fabricators and OEMs in the UAE: package GA, lube-oil and seal-gas layouts, piping and base frames. Design only.',
      h1='Compressor &amp; compander package design',
      intro=['Damodar Engineering Design provides compressor package design for fabricators, EPC contractors and equipment OEMs in the UAE, the GCC and India. Package layouts, lube-oil consoles, seal-gas racks, process piping and heavy base frames are developed together in one 3D assembly, then issued as GA and fabrication drawings in your title block.',
             'The work draws on compressor and compander packages designed in previous roles for a global compressor OEM, including a four-stage N₂ compander package for a shipyard newbuild and a four-stage natural gas compressor redesign that completed FAT in Singapore. Nozzle load checks are carried out by agreement, and FAT is supported on request.'],
      scope=['Process piping integration &amp; nozzle orientation', 'Lube-oil consoles &amp; seal-gas rack layouts', 'Heavy base frames &amp; acoustic enclosures', 'Suction/discharge piping &amp; tie-ins', 'Support layout &amp; FAT support; nozzle load checks by agreement'],
      deliver=['Package GA', 'Lube-oil &amp; seal-gas layouts', 'Piping &amp; base frame integration', 'Shop drawings', 'Weight &amp; CoG report'],
      codes=['API 614', 'API 617', 'API 692', 'ASME B31.3', 'ASME B16.5'], projects=['C-01', 'C-03'], faq=('Do you carry out nozzle load and stress checks?', 'Nozzle load checks are carried out by agreement, as part of the quoted scope. Package layout, piping routing and base frame design are always included, and FAT is supported on request.')),
 dict(slug='skid-package-design', icon='i-skid', crumb='Skid &amp; package design',
      title='Skid &amp; Package Design UAE | Damodar Engineering Design',
      desc='Skid design support for UAE fabricators and EPCs: 3D SolidWorks models, GA and fabrication drawings, piping isometrics and BOMs. You build, I design.',
      h1='Industrial skid &amp; package design',
      intro=['Industrial skid design for packaged equipment: 3D SolidWorks models, GA and fabrication drawings, welding and assembly drawings, piping isometrics and BOM schedules for skid-mounted packages. Work is delivered for fabricators, EPC contractors and OEMs across the UAE, the GCC and India, as a complete design package or as single deliverables that plug into your team’s workflow.',
             'Each skid is designed with the workshop in mind. Base frames, drip trays and lifting lugs, valve and instrument access, centre of gravity and transport are checked in the model before drawings are issued, so fewer questions reach the shop floor.'],
      scope=['3D SolidWorks modelling &amp; GA', 'Fabrication, welding &amp; assembly drawings', 'Piping isometrics &amp; BOM schedules', 'Base frames, drip trays &amp; lifting lugs', 'Beam selection, gussets &amp; anchor layouts', 'Pump baseplates &amp; vibration pads'],
      deliver=['3D assembly model', 'GA drawings', 'Fabrication &amp; assembly drawings', 'Piping isometrics &amp; BOM', 'Base frame fabrication drawings', 'Weight &amp; CoG report'],
      codes=['ASME B31.3', 'ASME B16.5', 'ASME B16.9'], projects=['C-03', 'P-01', 'F-07'], faq=('Can you design just the base frame or just the piping?', 'Yes. Each service runs as a complete skid package or as a single deliverable, such as a base frame, piping isometrics or a BOM, that plugs into your own team’s model and drawings.')),
 dict(slug='psa-nitrogen-package-design', icon='i-psa', crumb='PSA nitrogen package design',
      title='PSA Nitrogen Package Design | Damodar Engineering Design',
      desc='PSA nitrogen package design for fabricators and OEMs: CMS generator integration, air receivers, N₂ buffer vessels and valve skids, fabrication-ready.',
      h1='PSA nitrogen package design',
      intro=['PSA nitrogen generator package design for packaged-equipment manufacturers and EPC contractors: twin-tower carbon molecular sieve generators integrated with air receivers, nitrogen buffer vessels, valve manifolds and filtration skids, delivered as 3D models, skid GA and fabrication drawings.',
             'Experience includes a high-purity PSA nitrogen generation package for a national operator in India, with a 12 m³ receiver and a 25 m³ buffer vessel and an output of 99.9% purity at 6 barg. Shell and head sizing is coordinated with the vessel designer, and compressed-air quality follows ISO 8573-1 where the project specifies it.'],
      scope=['Twin-tower CMS generator integration', 'Air receivers &amp; N₂ buffer vessels', 'Valve manifolds &amp; filtration skids', 'Utility tie-ins &amp; vent silencing'],
      deliver=['Skid GA', 'Receiver &amp; buffer vessel layouts', 'Nozzle orientation drawings', 'Piping isometrics', 'BOM'],
      codes=['ASME VIII Div 1', 'IS 2825', 'ISO 8573-1', 'ASME B31.3'], projects=['P-01'], faq=('Do you size the receivers and buffer vessels?', 'Shell and head sizing is coordinated with the vessel designer. I integrate the generator, receivers, buffer vessels, valve manifolds and filtration into one skid and detail them for the workshop.')),
 dict(slug='fuel-system-design', icon='i-fuel', crumb='Fuel system design',
      title='Fuel System Design UAE | Damodar Engineering Design',
      desc='Fuel system design support for UAE fabricators: mobile fuelling stations, fuel skids and tanks, with GA, fit-out and fabrication drawings. Design only.',
      h1='Fuel system &amp; mobile fuelling station design',
      intro=['Fuel system design for mobile fuelling stations, fuel skids and storage tanks: 20 ft and 40 ft containerised stations, dual-compartment tanks with spill containment, Stage 1 vapour recovery and ATG integration, issued as GA, fit-out and fabrication drawings.',
             'Experience includes the Emarat 40 ft mobile fuelling unit (42,600 L gross, commissioned in the UAE) and a Maser portable fuelling unit for a commercial fleet, from a track record of seven fuel station units and more than 25 tanks from 500 L to 60 kL. Zone layout drawings are based on the client’s area classification, and codes such as UL 142 and UL 2085 are applied as the project specifies.'],
      scope=['20 ft &amp; 40 ft containerised stations', 'Dual-compartment tanks with spill containment', 'Stage 1 vapour recovery &amp; ATG', 'Single &amp; double-wall fuel tanks', 'Baffles, vortex breakers &amp; hydrotest fixtures', 'Zone layout drawings based on the client’s area classification'],
      deliver=['Station GA &amp; fit-out drawings', 'Tank &amp; containment drawings', 'Zone layout drawings', 'Fabrication drawings', 'BOM'],
      codes=['UL 142', 'UL 2085', 'IEC 60079', 'ATEX 2014/34/EU', 'ADR', 'TRAKHEES'], projects=['F-01', 'F-07'], faq=('Do you do the hazardous area classification?', 'No. Zone layout drawings are based on the client’s area classification. I then lay out the station, tanks, dispensers and containment to suit it, to the codes the project specifies.')),
 dict(slug='tank-and-vessel-design', icon='i-tank', crumb='Tank &amp; vessel design',
      title='Tank &amp; Vessel Design UAE | Damodar Engineering Design',
      desc='Tank and vessel design support for UAE fabricators: fuel tanks, nozzle orientations, hydrotest fixtures, fabrication drawings and BOMs. You build, I design.',
      h1='Storage tank &amp; pressure vessel design',
      intro=['Storage tank and pressure vessel design for fabricators, EPC contractors and equipment OEMs in the UAE, the GCC and India: single and double-wall fuel tanks, filter vessels and heavy tanks, issued as fabrication drawings, nozzle orientation drawings, hydrotest fixture details and weight, BOM and centre of gravity reports.',
             'The track record covers more than 25 tanks from 500 L to 60 kL, including a 6,000 L filter vessel with heavy tanks at 8.0 bar design pressure. Shell and dished-head sizing is coordinated with the vessel designer, while nozzles, manways, baffles, vortex breakers, hydrotest fixtures and transport tie-downs are detailed for the workshop.'],
      scope=['Single &amp; double-wall fuel tanks', 'Nozzles &amp; manways; shell/head sizing coordinated with the vessel designer', 'Baffles, vortex breakers &amp; hydrotest fixtures', 'Nozzle orientations &amp; transport tie-downs', 'Weight, BOM &amp; centre of gravity'],
      deliver=['Fabrication drawings', 'Nozzle orientation drawings', 'Hydrotest fixture details', 'Weight, BOM &amp; CoG'],
      codes=['UL 142', 'UL 2085', 'ASME VIII Div 1', 'API 650 · vertical atmospheric'],
      codes_note='UL 142 and UL 2085 apply to horizontal fuel tanks, ASME VIII Div 1 to pressure vessels, and API 650 only to vertical atmospheric tanks.',
      projects=['S-01', 'F-01'], faq=('Do you do the pressure vessel calculations?', 'Shell and dished-head sizing is coordinated with the vessel designer. I detail nozzles, manways, baffles, vortex breakers, hydrotest fixtures and tie-downs, and issue the fabrication drawings, BOM and centre of gravity.')),
]

for p in PAGES:
    assert len(plain(p['title'])) < 60, p['title']
    assert len(p['desc']) < 160, (len(p['desc']), p['slug'])
    for c in p['codes']:
        assert '<span class="tag">' + c in home, c

# Turnaround and pricing answers: fill in once DD confirms them (None leaves the question out).
TURNAROUND = 'It depends on the scope of work. Once I have reviewed your specification, I confirm the schedule with the quote, and I work to the target date agreed with you.'
PRICING = 'Each quote is based on the project requirements: the scope, the deliverables and the schedule. Send your spec and I reply with a quote within one working day.'


def faqs(p):
    codes = ', '.join(c.split(' · ')[0] for c in p['codes'])
    items = [
        ('Do you fabricate, or only design?', 'Design only. Damodar Engineering Design works for fabricators, EPC contractors and OEMs as an outside design office. You build the package; I supply the 3D model and the drawings your workshop builds from, in your title block.'),
        ('What do you need from me to quote?', 'The specification or tender documents, datasheets or P&amp;IDs if you have them, the governing codes, the deliverables you need and your target date. Send what you have and I reply within one working day.'),
        ('Which codes do you work to on this kind of package?', 'Typically %s, always as the project specification requires. Listing a code does not imply certification.' % codes),
        p['faq'],
        ('Which CAD software and file formats do you use?', '3D models are built in SolidWorks, with drawings in AutoCAD or Inventor. Drawings are issued in your title block and formats, under revision control.'),
        ('Can you sign an NDA?', 'Yes. Client drawings are treated as confidential, and I am happy to sign an NDA before you send specifications or drawings.'),
        ('Do you support the workshop during fabrication?', 'Yes. I answer shop-floor queries, review concessions and as-built markups, and support FAT and SAT on request.'),
    ]
    if TURNAROUND:
        items.insert(2, ('How long does a design take?', TURNAROUND))
    if PRICING:
        items.insert(3, ('How do you price design work?', PRICING))
    return items


for p in PAGES:
    url = '%s/services/%s/' % (SITE, p['slug'])
    qa = faqs(p)
    faq_ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in qa]}, ensure_ascii=False)
    faq_html = ''.join('<details class="faq-i"><summary><h3>%s</h3></summary><p>%s</p></details>' % (q, a) for q, a in qa)
    crumbs = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Services', 'item': SITE + '/services/'},
        {'@type': 'ListItem', 'position': 3, 'name': re.sub(r'&amp;', '&', p['crumb']), 'item': url}]}, ensure_ascii=False)
    others = [q for q in PAGES if q is not p]
    rel = ('\n      <nav class="rel-svc" aria-label="Other services">'
           + ''.join('<a href="/services/%s/">%s →</a>' % (q['slug'], q['crumb']) for q in others) + '</nav>')
    steps = ''.join('<li><div><h3>%s</h3><p>%s</p></div></li>' % st for st in stages)
    page = page_head(p['title'], p['desc'], url, LD % crumbs + LD % faq_ld) + f'''
<body>
<a class="skip" href="#main">Skip to content</a>
{sprite}

{mark(header, 'services')}

<main id="top">
<span id="main" tabindex="-1"></span>
<section class="svc-hero" aria-labelledby="svc-title">
  <div class="wrap svc-hero-in">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li><a href="/services/">Services</a></li><li aria-current="page">{p['crumb']}</li></ol></nav>
      <span class="code eyebrow">Design service</span>
      <h1 id="svc-title">{p['h1']}</h1>
      <div class="svc-intro"><p>{p['intro'][0]}</p><p>{p['intro'][1]}</p></div>
      <div class="svc-hero-ctas"><a class="b3 primary" href="/contact/">Request a quote</a><a class="b3 secondary" href="/projects/">View project experience</a></div>
    </div>
    <aside class="svc-glance" aria-label="At a glance">
      <svg class="ico svc-ic" viewBox="0 0 48 48" aria-hidden="true"><use href="#{p['icon']}"/></svg>
      <div><h2>Typical deliverables</h2><div class="dl-chips">{''.join('<span class="tag">%s</span>' % d for d in p['deliver'])}</div></div>
      <div><h2>Based in</h2><p class="muted" style="margin:0">Sharjah, UAE · serving the UAE, GCC and India</p></div>
    </aside>
  </div>
</section>

<section class="band alt" aria-labelledby="scope-title">
  <div class="wrap">
    <div class="sec-head"><span class="code eyebrow">Scope</span><h2 id="scope-title">Typical scope and deliverables</h2><p class="muted">Delivered as a complete design package or as single deliverables, in your title block and formats.</p></div>
    <div class="svc-two">
      <div class="card"><div class="card-head code"><span class="eyebrow">Typical scope</span></div><div class="card-body"><ul class="svc-list">{''.join('<li>%s</li>' % x for x in p['scope'])}</ul></div></div>
      <div class="card"><div class="card-head code"><span class="eyebrow">Deliverables</span></div><div class="card-body"><ul class="svc-list">{''.join('<li>%s</li>' % x for x in p['deliver'])}</ul></div></div>
    </div>
  </div>
</section>

<section class="band" aria-labelledby="codes-title">
  <div class="wrap">
    <div class="sec-head"><span class="code eyebrow">Standards</span><h2 id="codes-title">Relevant codes and standards</h2></div>
    <div class="svc-codes code">{''.join('<span class="tag">%s</span>' % c for c in p['codes'])}</div>
    {('<p class="cap-note">%s</p>' % p['codes_note']) if p.get('codes_note') else ''}<p class="muted cap-note">{DISCLAIMER}</p>
  </div>
</section>

<section class="band alt" aria-labelledby="proj-title">
  <div class="wrap">
    <div class="sec-head"><span class="code eyebrow">Project experience</span><h2 id="proj-title">Related project experience</h2><p class="muted">Projects delivered as lead/senior design engineer in previous roles.</p></div>
    <div class="grid svc-proj">
      {(chr(10) + '      ').join(project(r) for r in p['projects'])}
    </div>
  </div>
</section>

<section class="band" aria-labelledby="proc-title">
  <div class="wrap">
    <div class="sec-head"><span class="code eyebrow">Process</span><h2 id="proc-title">How a project runs</h2><p class="muted">Seven stages from enquiry to documentation and handover.</p></div>
    <ol class="steps">{steps}</ol>
    <a class="svc-steps-link" href="/process/">See each stage’s inputs, deliverables and review points →</a>
  </div>
</section>

<section class="band alt" aria-labelledby="faq-title">
  <div class="wrap">
    <div class="sec-head"><span class="code eyebrow">FAQ</span><h2 id="faq-title">Common questions</h2></div>
    <div class="faq">{faq_html}</div>
  </div>
</section>

{cta_band(rel)}
</main>
{mark(menu, 'services')}
{fabs}

{footer}

<script src="/assets/site.js"></script>
</body>
</html>
'''
    write('services/%s/index.html' % p['slug'], page)
print('built', len(PAGES), 'pages')


# ---------- one page per menu item, and a shorter home page
def section_at(i):
    """The <section> starting at index i, up to its closing tag (sections are not nested)."""
    return home[i:home.index('</section>', i) + len('</section>')]


SECTIONS = {k: section_at(home.rindex('<section', 0, home.index(' id="%s"' % k))) for k in PAGE_IDS + ['why']}
for k, v in SECTIONS.items():
    assert ' id="%s"' % k in v.split('>', 1)[0], k
collab = section_at(home.index('<section class="band alt">\n  <div class="wrap">\n    <div class="sec-head"><span class="code eyebrow">Collaboration</span>'))

def lift_head(section):
    """Move a section's heading block into the page hero; its heading becomes the page's h1."""
    m = re.search(r'\n *<div class="sec-head"><span class="code eyebrow">(.*?)</span><h2[^>]*>(.*?)</h2>(.*?)</div>(?=\n)', section)
    body = section[:m.start()] + section[m.end():]
    body = re.sub(r'^(<section[^>]*?) aria-labelledby="[^"]*"', r'\1', body)
    if '<h3' in body and '<h2' not in body.split('<h3', 1)[0]:  # keep the outline h1 > h2 > h3 for screen readers
        body = body.replace('>', '><h2 class="sr-only">%s</h2>' % m.group(1), 1)
    return m.group(1), m.group(2), m.group(3), body


ABOUT_LEAD = '<p>The design practice, the engineer behind it and why fabricators, EPC contractors and OEMs work with it.</p>'
SECTION_PAGES = [
    dict(k='services', name='Services', title='Design Services | Damodar Engineering Design',
         desc='Outsourced design for fabricators, EPCs and OEMs: compressor, PSA nitrogen, skid, fuel system and tank packages. Design only, not fabrication.',
         parts=['services', collab]),
    dict(k='projects', name='Projects', title='Project Experience | Damodar Engineering Design',
         desc='Selected compressor, mobile fuelling, PSA nitrogen and tank projects with design scope, capacity and governing codes.',
         parts=['projects']),
    dict(k='about', name='About', title='About | Damodar Engineering Design',
         desc='Founder-led mechanical design practice in Sharjah, UAE: drawings checked for fit-up, weld access, lifting and transport.',
         head=('About', 'About Damodar Engineering Design', ABOUT_LEAD), parts=['about', 'why']),
    dict(k='capabilities', name='Capabilities', title='Standards &amp; CAD Capabilities | Damodar Engineering Design',
         desc='The codes and standards, CAD tools and drawing types behind each design package: ASME, API, UL, IEC and ISO.',
         parts=['capabilities']),
    dict(k='process', name='Process', title='Design Process | Damodar Engineering Design',
         desc='Seven stages from enquiry to issued drawings, each with a client input, engineering activity, deliverable and review point.',
         parts=['process']),
    dict(k='contact', name='Contact', title='Request a quote | Damodar Engineering Design',
         desc='Send your spec or tender for skid, package, tank or fuel system design. WhatsApp, call or email; reply within one working day. Sharjah, UAE.',
         parts=['contact']),
]




for p in SECTION_PAGES:
    assert len(p['desc']) < 160, (len(p['desc']), p['k'])
    url = '%s/%s/' % (SITE, p['k'])
    parts = [SECTIONS.get(x, x) for x in p['parts']]
    if 'head' in p:
        eyebrow, h1, lead = p['head']
    else:
        eyebrow, h1, lead, parts[0] = lift_head(parts[0])
    crumbs = json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': p['name'], 'item': url}]}, ensure_ascii=False)
    body = relink('\n\n'.join(parts) + ('' if p['k'] == 'contact' else '\n\n' + cta_band()))
    page = page_head(p['title'], p['desc'], url, LD % crumbs) + f'''
<body>
<a class="skip" href="#main">Skip to content</a>
{sprite}

{mark(header, p['k'])}

<main id="top">
<span id="main" tabindex="-1"></span>
<section class="page-hero" aria-labelledby="page-title">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li><li aria-current="page">{p['name']}</li></ol></nav>
    <span class="code eyebrow">{eyebrow}</span>
    <h1 id="page-title">{h1}</h1>
    {lead}
  </div>
</section>

{body}
</main>
{mark(menu, p['k'])}
{fabs}

{footer}

<script src="/assets/site.js"></script>
</body>
</html>
'''
    write('%s/index.html' % p['k'], page)

# ---------- home: hero, capability strip, codes and track record, then a guide to the other pages
EXPLORE_ITEMS = [
    ('services', 'Design services', 'Compressor, PSA nitrogen, skid, fuel system and tank design, as a full package or a single deliverable.', 'See services'),
    ('projects', 'Project experience', 'Selected compressor, fuelling station, nitrogen and tank projects, with scope, capacity and codes.', 'See projects'),
    ('about', 'About', 'A founder-led design office in Sharjah that thinks like the workshop.', 'About us'),
    ('capabilities', 'Capabilities', 'The codes, CAD tools and drawing types behind each design package.', 'See capabilities'),
    ('process', 'Process', 'Seven stages from enquiry to issued drawings, with a review point at each.', 'See the process'),
    ('contact', 'Request a quote', 'Send your spec or tender. I reply within one working day.', 'Contact'),
]
EXPLORE = ('<section class="band alt" aria-labelledby="explore-title">\n  <div class="wrap">\n'
           '    <div class="sec-head"><span class="code eyebrow">Explore</span><h2 id="explore-title">Find what you need</h2>'
           '<p class="muted">Each part of the practice has its own page.</p></div>\n    <div class="grid g3 explore">\n'
           + '\n'.join('      <a class="card" href="/%s/"><div class="card-head code"><span class="tag ink">%02d</span></div>'
                       '<div class="card-body"><h3>%s</h3><p>%s</p><span class="ex-go">%s →</span></div></a>' % (k, i + 1, t, d, g)
                       for i, (k, t, d, g) in enumerate(EXPLORE_ITEMS))
           + '\n    </div>\n  </div>\n</section>')

# old links such as damodarengineering.com/#contact open the matching page
REDIRECT = ("<script>(function(){var h=location.hash.slice(1),m={why:'/about/#why',codes:'/capabilities/#codes'"
            + ''.join(",%s:'/%s/'" % (k, k) for k in PAGE_IDS)
            + "};if(m.hasOwnProperty(h))location.replace(m[h])})();</script>\n")
ms, me = home.index('<main id="top">'), home.index('</main>')
main = home[ms:me]
main = main[:main.index('<section class="band alt" id="services">')] + EXPLORE + '\n\n' + cta_band() + '\n'
out = home[:ms] + main + home[me:]
out = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="/assets/site.css">', out, count=1, flags=re.S)
out = out.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + REDIRECT, 1)
out = out.replace('href="images/', 'href="/images/')
out = out.replace('<html lang="en">', '<html lang="en">\n<!-- Built by tools/build_pages.py from src/site.html: edit that file, then run the script. -->', 1)
for js in SHARED_JS:
    assert out.count(js) == 1
    out = out.replace(js + '\n', '')
home_js = between(out, '<script>\n\n\n', '</script>')
write('assets/home.js', home_js[len('<script>'):-len('</script>')].strip() + '\n')
out = out.replace(home_js, '<script src="/assets/site.js"></script>\n<script src="/assets/home.js"></script>')
assert out.count('/assets/site.js') == 1 and out.count('/assets/home.js') == 1
out = relink(out, top=False)
assert 'id="rfq"' not in out and 'class="hero3"' in out
write('index.html', out)
print('built the home page and', len(SECTION_PAGES), 'section pages')

# ---------- sitemap: always the same list as the pages built above
paths = ['/'] + ['/%s/' % p['k'] for p in SECTION_PAGES] + ['/services/%s/' % p['slug'] for p in PAGES]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join('  <url><loc>%s%s</loc></url>\n' % (SITE, x) for x in paths) + '</urlset>\n')

# ---------- _headers: browser caching and security rules, applied by Cloudflare
# The home page keeps one small inline script (old #section links); its hash is the only inline script allowed.
inline = between(REDIRECT, '<script>', '</script>')[len('<script>'):-len('</script>')]
inline_hash = base64.b64encode(hashlib.sha256(inline.encode('utf-8')).digest()).decode()
CSP = '; '.join([
    "default-src 'self'",
    "script-src 'self' 'sha256-%s' https://static.cloudflareinsights.com" % inline_hash,  # Cloudflare Web Analytics
    "connect-src 'self' https://cloudflareinsights.com",
    "style-src 'self' 'unsafe-inline'",  # style="" attributes in the drawings
    "img-src 'self' data:",
    "object-src 'none'", "base-uri 'self'", "form-action 'self' mailto:", "frame-ancestors 'self'",
])
write('_headers', f"""# Written by tools/build_pages.py: change the rules there.
/*
  Content-Security-Policy: {CSP}
  Strict-Transport-Security: max-age=31536000
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()

# pictures and fonts rarely change: let browsers keep them (rename a file to force an update sooner)
/frames/*
  Cache-Control: public, max-age=604800

/images/*
  Cache-Control: public, max-age=604800

/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable
""")
