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

This also writes `assets/site.css`, `assets/site.js` and `sitemap.xml`. Commit the regenerated files with your change.

`_headers` sets browser caching and security headers on Cloudflare. Pictures are cached for a week,
so give a changed picture a new file name.
