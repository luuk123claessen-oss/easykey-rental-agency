# propertydirect.nl

Static site in English (`/`) and Dutch (`/nl/`). Pages are generated, so edit the source and not the HTML.

- Texts and pages: `scripts/site/build.py`
- City pages: `scripts/site/cities.py`
- Guides and legal texts: `scripts/site/docs/`
- Design: `css/style.css`. Behaviour and forms: `js/home.js`

Build: `python3 scripts/site/build.py`. Push to `main` to publish.

The New Year offer switches itself off on 1 February 2027 on the page. Remove its text from `build.py` and the legal docs after that date.
