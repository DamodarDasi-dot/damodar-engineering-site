# damodar-engineering-site
Website for Damodar Engineering Design · damodarengineering.com

## Pages

Each menu item has its own page: `/` (home), `/services/`, `/projects/`, `/about/`,
`/capabilities/`, `/process/` and `/contact/`, plus the five service detail pages under
`/services/<slug>/`. Old links to home page sections (such as `/#contact`) open the matching page.

## Editing

`src/site.html` is the master copy of the whole site (styles, header, footer, scripts and
every section). It is not published. Edit it, then rebuild all pages:

    python tools/build_pages.py

This also writes `assets/site.css`, `assets/site.js`, `assets/home.js`, `sitemap.xml` and `_headers`. Commit the regenerated files with your change.

`_headers` sets browser caching and security headers on Cloudflare. Pictures are cached for a week,
so give a changed picture a new file name.

## Tests

    pip install -r tests/requirements.txt
    python -m playwright install chromium
    python -m pytest tests

They open every page in a real browser (menu, project filters, quote form, hero, security rules, page weight)
and check links, headings and that the built pages match `src/site.html`. GitHub runs them on every pull request.
