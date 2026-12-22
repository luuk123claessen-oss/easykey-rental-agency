#!/usr/bin/env python3
"""Builds every public page of propertydirect.nl, in English (/) and Dutch (/nl/).
Run: python3 scripts/site/build.py   Then commit the generated HTML."""
import os, json, re, html, datetime
from cities import CITIES, SOURCE, MARKET
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'https://propertydirect.nl'; V = '21'; UPDATED = '2026-12-22'; KVK = '42214689'
PROV = open(os.path.join(HERE, 'provinces.svg.txt')).read()
e = html.escape
MARK = '<svg class="mark" viewBox="0 0 158 120" width="{w}" height="{h}" aria-hidden="true" focusable="false"><path class="mp" d="M16 108 V14 H48 A22 22 0 0 1 48 58 H16"/><path class="md" d="M86 108 V14 H96 A47 47 0 0 1 96 108 Z"/></svg>'
def mark(w=45, h=34): return MARK.format(w=w, h=h)

class P:
    """Page context: picks the language and resolves links."""
    def __init__(s, l): s.l = l; s.i = 0 if l == 'en' else 1
    def __call__(s, en, nl): return (en, nl)[s.i]
def city_slug(c, l): return c.get('nlslug', c['slug']) if l == 'nl' else c['slug']
URLS = {'home': ('/', '/nl/'), 'buy': ('/buying-and-selling', '/nl/kopen-en-verkopen'), 'cities': ('/rent/', '/nl/huren/'),
        'guides': ('/guides/', '/nl/gidsen/'), 'first-week': ('/guides/first-week', '/nl/gidsen/eerste-week'),
        'rental-contract': ('/guides/rental-contract', '/nl/gidsen/huurcontract'), 'rental-scams': ('/guides/rental-scams', '/nl/gidsen/huurfraude'),
        'budget': ('/guides/rent-by-budget', '/nl/gidsen/huren-met-jouw-budget'), 'agent-fees': ('/guides/rental-agent-fees', '/nl/gidsen/kosten-aanhuurmakelaar'),
        'students': ('/students', '/nl/studenten'), 'professionals': ('/young-professionals', '/nl/young-professionals'), 'expats': ('/expats', '/nl/expats'),
        'terms': ('/terms', '/nl/voorwaarden'), 'privacy': ('/privacy', '/nl/privacy'), 'mandate': ('/mandate', '/nl/opdracht')}
for c in CITIES: URLS['city-' + c['slug']] = ('/rent/' + c['slug'], '/nl/huren/' + city_slug(c, 'nl'))
def url(k, l): return URLS[k][0 if l == 'en' else 1]

def pic(name, alt='', sizes='100vw', big=1280, small=720, w=1280, h=720, lazy=True, cls=''):
    b = f'/assets/media/{name}'
    return (f'<picture{" class=" + chr(34) + cls + chr(34) if cls else ""}><source type="image/avif" srcset="{b}-{small}.avif {small}w, {b}-{big}.avif {big}w" sizes="{sizes}">'
            f'<img src="{b}-{small}.webp" srcset="{b}-{small}.webp {small}w, {b}-{big}.webp {big}w" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else " fetchpriority=" + chr(34) + "high" + chr(34)} decoding="async"></picture>')

ORG = {"@type": ["RealEstateAgent", "Organization"], "@id": SITE + "/#organization", "name": "Property Direct", "alternateName": "PD Rental Agency",
       "url": SITE + "/", "logo": SITE + "/icon-512.png", "image": SITE + "/og-image.png",
       "identifier": {"@type": "PropertyValue", "propertyID": "KvK", "value": KVK},
       "areaServed": [{"@type": "Country", "name": "Netherlands"}] + [{"@type": "City", "name": c['en']} for c in CITIES],
       "knowsLanguage": ["en", "nl"]}
def faq_ld(items): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
def crumbs(l, trail): return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}
def faq_html(items): return '<div class="faq">' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

def page(key, l, title, desc, body, ld=(), hero_dark=False, og='og-image.png', preload=''):
    t = P(l); other = 'nl' if l == 'en' else 'en'; u = url(key, l)
    nav = [(url('home', l) + '#how', t('How it works', 'Werkwijze')), (url('home', l) + '#fee', t('Fee', 'Tarief')), (url('cities', l), t('Cities', 'Steden')),
           (url('buy', l), t('Buying and selling', 'Kopen en verkopen')), (url('guides', l), t('Guides', 'Gidsen'))]
    cta = url('home', l) + '#register' if key != 'buy' else '#request'
    ctat = t('Find my home', 'Vind mijn woning') if key != 'buy' else t('Get in touch', 'Neem contact op')
    navh = ''.join(f'<a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == u else ""}>{n}</a>' for h, n in nav)
    graph = {"@context": "https://schema.org", "@graph": [ORG, {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Property Direct", "publisher": {"@id": SITE + "/#organization"}, "inLanguage": ["en", "nl"]},
             {"@type": "WebPage", "@id": SITE + u + "#page", "url": SITE + u, "name": title, "description": desc, "inLanguage": l, "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#organization"}, "dateModified": UPDATED}, *ld]}
    promo = t('New Year offer: pay 1 month’s rent instead of 1.5', 'Nieuwjaarsactie: 1 maand huur in plaats van 1,5')
    promo2 = t('for mandates signed by 31 January 2027', 'voor opdrachten getekend t/m 31 januari 2027')
    foot_c = ''.join(f'<li><a href="{url("city-" + c["slug"], l)}">{t("Rent in ", "Huren in ")}{c[l]}</a></li>' for c in CITIES)
    out = f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{SITE}{u}">
<link rel="alternate" hreflang="en" href="{SITE}{url(key, 'en')}">
<link rel="alternate" hreflang="nl" href="{SITE}{url(key, 'nl')}">
<link rel="alternate" hreflang="x-default" href="{SITE}{url(key, 'en')}">
<meta name="theme-color" content="#0B2A20">
{'<meta name="google-site-verification" content="rMCgojih0Ou42fGrG7H8hJxqrRkQRYMzkLprGMRtSgo">' + chr(10) if key == 'home' else ''}<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Property Direct">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{u}">
<meta property="og:locale" content="{t('en_GB', 'nl_NL')}">
<meta property="og:locale:alternate" content="{t('nl_NL', 'en_GB')}">
<meta property="og:image" content="{SITE}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{preload}<link rel="preload" href="/fonts/inter-tight-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/style.css?v={V}">
<script>(function(d){{if(Date.now()>=Date.parse('2027-02-01T00:00:00+01:00'))d.setAttribute('data-promo','off');{"if(/[?&]lang=nl/.test(location.search))location.replace('" + url(key, 'nl') + "'+location.hash);" if l == 'en' else ''}}})(document.documentElement)</script>
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False).replace('<', chr(92) + 'u003c')}</script>
</head>
<body class="{'over' if hero_dark else 'flat'}">
<a class="skip" href="#main">{t('Skip to content', 'Naar de inhoud')}</a>
<a class="promo on-promo" href="{url('home', l)}#fee"><strong>{promo}</strong> <span>{promo2}</span></a>
<header class="top" id="top">
<div class="wrap bar">
<a class="brand" href="{url('home', l)}" aria-label="Property Direct, {t('home', 'startpagina')}">{mark()}<span>Property Direct</span></a>
<nav class="menu" aria-label="{t('Main menu', 'Hoofdmenu')}">{navh}</nav>
<div class="end"><a class="langsw" href="{url(key, other)}" hreflang="{other}" lang="{other}" aria-label="{t('Bekijk deze pagina in het Nederlands', 'View this page in English')}">{t('NL', 'EN')}</a>
<a class="btn btn-top" href="{cta}">{ctat}</a>
<details class="mob"><summary aria-label="Menu"><i></i><i></i></summary><nav aria-label="{t('Mobile menu', 'Mobiel menu')}">{navh}<a class="btn" href="{cta}">{ctat}</a></nav></details></div>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
<div class="wrap">
<div class="foot-top">{mark(92, 70)}<p>{t('Property, taken care of.', 'Vastgoed, goed geregeld.')}</p></div>
<div class="foot-cols">
<div><h2>{t('Services', 'Diensten')}</h2><ul><li><a href="{url('home', l)}#register">{t('Find a rental home', 'Huurwoning zoeken')}</a></li><li><a href="{url('buy', l)}">{t('Buying and selling', 'Kopen en verkopen')}</a></li><li><a href="{url('students', l)}">{t('For students', 'Voor studenten')}</a></li><li><a href="{url('professionals', l)}">{t('For young professionals', 'Voor young professionals')}</a></li><li><a href="{url('expats', l)}">{t('For expats', 'Voor expats')}</a></li><li><a href="{url('home', l)}#fee">{t('Our fee', 'Ons tarief')}</a></li></ul></div>
<div class="wide"><h2>{t('Cities', 'Steden')}</h2><ul class="two">{foot_c}</ul></div>
<div><h2>{t('Guides', 'Gidsen')}</h2><ul><li><a href="{url('budget', l)}">{t('Renting on your budget', 'Huren met jouw budget')}</a></li><li><a href="{url('agent-fees', l)}">{t('What an agent costs', 'Wat een makelaar kost')}</a></li><li><a href="{url('rental-contract', l)}">{t('Reading a Dutch lease', 'Een huurcontract lezen')}</a></li><li><a href="{url('rental-scams', l)}">{t('Spotting a rental scam', 'Huurfraude herkennen')}</a></li><li><a href="{url('first-week', l)}">{t('Your first week', 'Je eerste week')}</a></li></ul></div>
<div><h2>{t('Company', 'Bedrijf')}</h2><ul><li>Property Direct vof</li><li>KvK {KVK}</li><li><a href="{url('terms', l)}">{t('Terms and conditions', 'Algemene voorwaarden')}</a></li><li><a href="{url('mandate', l)}">{t('Mandate and cancellation', 'Opdracht en annuleren')}</a></li><li><a href="{url('privacy', l)}">Privacy</a></li><li><a href="/assets/media/CREDITS.md">{t('Photo credits', 'Fotocredits')}</a></li></ul></div>
</div>
<p class="copy">© 2026 Property Direct</p>
</div>
</footer>
<script src="/js/config.js?v={V}" defer></script><script src="/js/home.js?v={V}" defer></script>
</body>
</html>
'''
    path = u.lstrip('/'); path = path + 'index.html' if (path == '' or path.endswith('/')) else path + '.html'
    fp = os.path.join(ROOT, path); os.makedirs(os.path.dirname(fp) or '.', exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(out)

def radios(name, opts, legend, t):
    return (f'<fieldset data-field="{name}"><legend>{legend}</legend><div class="opts">' + ''.join(f'<label><input type="radio" name="{name}" value="{e(v)}" required><span>{lab}</span></label>' for v, lab in opts) + '</div><p class="msg" role="status"></p></fieldset>')
def field(name, label, t, typ='text', req=True, auto='', ph=''):
    return f'<div class="fld" data-field="{name}"><label for="f-{name}">{label}</label><input id="f-{name}" name="{name}" type="{typ}"{" required" if req else ""}{f" autocomplete={chr(34)}{auto}{chr(34)}" if auto else ""}{f" placeholder={chr(34)}{ph}{chr(34)}" if ph else ""}><p class="msg" role="status"></p></div>'

def shell_form(kind, l, steps, consent, okh, okp, subject):
    t = P(l); n = len(steps)
    panes = ''.join(f'<div class="pane" data-pane="{i + 1}"{"" if i == 0 else " hidden"}><h3 tabindex="-1">{h}</h3>{b}</div>' for i, (h, b) in enumerate(steps))
    return f'''<form class="form" data-kind="{kind}" data-subject="{subject}" data-lang="{l}" novalidate>
<div class="prog" role="progressbar" aria-valuemin="1" aria-valuemax="{n}" aria-valuenow="1" aria-label="{t('Progress', 'Voortgang')}">{''.join('<i></i>' for _ in range(n))}</div>
{panes}
<div class="last" hidden><label class="check"><input type="checkbox" name="akkoord"><span>{consent} <a href="{url('privacy', l)}">{t('Privacy policy', 'Privacybeleid')}</a>.</span></label><p class="msg" role="status" data-consent></p><div class="hp" aria-hidden="true"><label>Leave empty <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label></div></div>
<p class="err" role="alert"></p>
<div class="acts"><button type="button" class="btn ghost" data-prev hidden>{t('Back', 'Vorige')}</button><button type="button" class="btn" data-next>{t('Continue', 'Verder')}</button><button type="submit" class="btn" data-send hidden>{t('Send my request', 'Verstuur mijn aanvraag')}</button></div>
<div class="done" hidden tabindex="-1"><h3>{okh}</h3><p>{okp}</p></div>
</form>'''

BUD = [('Tot € 800', '€ 800', 0, 800), ('€ 800 – € 1.200', '€ 1,200', 800, 1200), ('€ 1.200 – € 1.800', '€ 1,800', 1200, 1800), ('€ 1.800 – € 2.500', '€ 2,500', 1800, 2500), ('€ 2.500+', '', 2500, 0)]
def rent_form(l):
    t = P(l)
    ty = [('Kamer', t('Room', 'Kamer')), ('Studio', 'Studio'), ('Appartement', t('Apartment', 'Appartement')), ('Huis', t('House', 'Huis'))]
    bud = [('Tot € 800', t('Up to € 800', 'Tot € 800')), ('€ 800 – € 1.200', t('€ 800 to 1,200', '€ 800 tot 1.200')), ('€ 1.200 – € 1.800', t('€ 1,200 to 1,800', '€ 1.200 tot 1.800')), ('€ 1.800 – € 2.500', t('€ 1,800 to 2,500', '€ 1.800 tot 2.500')), ('€ 2.500+', t('€ 2,500 or more', '€ 2.500 of meer'))]
    s1 = radios('op_zoek_naar', ty, t('Type of home', 'Soort woning'), t) + field('regio', t('City or region', 'Stad of regio'), t, auto='address-level2', ph=t('A city, or anywhere', 'Een stad, of heel Nederland')) + radios('budget', bud, t('Budget per month, everything included', 'Budget per maand, alles inbegrepen'), t)
    s2 = radios('gewenste_ingangsdatum', [('Zo snel mogelijk', t('As soon as possible', 'Zo snel mogelijk')), ('Binnen 1 maand', t('Within 1 month', 'Binnen 1 maand')), ('Binnen 3 maanden', t('Within 3 months', 'Binnen 3 maanden')), ('Nog geen idee', t('Not sure yet', 'Weet ik nog niet'))], t('When would you like to move?', 'Wanneer wil je verhuizen?'), t) + radios('huurperiode', [('Korter dan 6 maanden', t('Under 6 months', 'Korter dan 6 maanden')), ('6 - 12 maanden', t('6 to 12 months', '6 tot 12 maanden')), ('1 - 2 jaar', t('1 to 2 years', '1 tot 2 jaar')), ('Langer dan 2 jaar', t('Longer', 'Langer'))], t('For how long?', 'Voor hoelang?'), t) + radios('aantal_personen', [('1', t('Just me', 'Alleen ik')), ('2', '2'), ('3', '3'), ('4+', t('4 or more', '4 of meer'))], t('How many people?', 'Met hoeveel personen?'), t)
    s3 = radios('profiel', [('Internationale student', 'Student'), ('Young professional', 'Young professional'), ('Expat', 'Expat'), ('Anders', t('Other', 'Anders'))], t('You are', 'Je bent'), t) + '<div class="two-f">' + field('naam', t('Name', 'Naam'), t, auto='name') + field('email', 'Email' if l == 'en' else 'E-mail', t, 'email', auto='email') + '</div>' + field('telefoon', t('Phone or WhatsApp (optional)', 'Telefoon of WhatsApp (optioneel)'), t, 'tel', False, 'tel')
    return shell_form('huren', l, [(t('Your home', 'Je woning'), s1), (t('Your plans', 'Je plannen'), s2), (t('About you', 'Over jou'), s3)],
        t('Property Direct may use my details to contact me and look for a home for me. This is not a mandate yet and costs nothing.', 'Property Direct mag mijn gegevens gebruiken om contact op te nemen en een woning voor me te zoeken. Dit is nog geen opdracht en kost niets.'),
        t('Thank you. We have your request.', 'Bedankt. Je aanvraag is binnen.'), t('We will contact you within one working day.', 'We nemen binnen één werkdag contact met je op.'), 'Nieuwe zoekopdracht via Property Direct website')
def buy_form(l):
    t = P(l)
    s1 = radios('wens', [('Kopen', t('I want to buy', 'Ik wil kopen')), ('Verkopen', t('I want to sell', 'Ik wil verkopen')), ('Kopen en verkopen', t('Both', 'Allebei')), ('Advies', t('I would like advice', 'Ik wil advies'))], t('What are your plans?', 'Wat zijn je plannen?'), t) + field('regio', t('City or region', 'Stad of regio'), t, auto='address-level2') + radios('op_zoek_naar', [('Appartement', t('Apartment', 'Appartement')), ('Huis', t('House', 'Huis')), ('Nieuwbouw', t('New build', 'Nieuwbouw')), ('Belegging', t('Investment property', 'Beleggingspand'))], t('Type of property', 'Soort vastgoed'), t)
    s2 = radios('prijsklasse', [('Tot € 300.000', t('Up to € 300,000', 'Tot € 300.000')), ('€ 300.000 – € 500.000', t('€ 300,000 to 500,000', '€ 300.000 tot 500.000')), ('€ 500.000 – € 750.000', t('€ 500,000 to 750,000', '€ 500.000 tot 750.000')), ('€ 750.000+', t('€ 750,000 or more', '€ 750.000 of meer')), ('Onbekend', t('Not sure', 'Weet ik niet'))], t('Price range', 'Prijsklasse'), t) + radios('gewenste_ingangsdatum', [('Zo snel mogelijk', t('As soon as possible', 'Zo snel mogelijk')), ('Binnen 3 maanden', t('Within 3 months', 'Binnen 3 maanden')), ('Binnen 1 jaar', t('Within a year', 'Binnen een jaar')), ('Ik oriënteer me', t('Just exploring', 'Ik oriënteer me'))], t('When?', 'Wanneer?'), t) + '<div class="two-f">' + field('naam', t('Name', 'Naam'), t, auto='name') + field('email', 'Email' if l == 'en' else 'E-mail', t, 'email', auto='email') + '</div>' + field('telefoon', t('Phone or WhatsApp (optional)', 'Telefoon of WhatsApp (optioneel)'), t, 'tel', False, 'tel')
    return shell_form('kopen-verkopen', l, [(t('Your plans', 'Je plannen'), s1), (t('The details', 'De details'), s2)],
        t('Property Direct may use my details to contact me about this request. It costs nothing and commits me to nothing.', 'Property Direct mag mijn gegevens gebruiken om over deze aanvraag contact op te nemen. Het kost niets en verplicht me tot niets.'),
        t('Thank you. We have your request.', 'Bedankt. Je aanvraag is binnen.'), t('We will contact you within one working day to talk it through.', 'We nemen binnen één werkdag contact met je op om het door te spreken.'), 'Nieuwe aanvraag kopen of verkopen via Property Direct website')

def nlmap(l, current=None):
    pins = ''
    side = {'haarlem': 'l', 'the-hague': 'l', 'rotterdam': 'l', 'tilburg': 'l', 'maastricht': 'l'}
    for c in CITIES:
        x = (c['lon'] - 3.36) / 3.87 * 448 + 10; y = (53.55 - c['lat']) / 2.80 * 526 + 18
        s = side.get(c['slug'], 'r'); a = 'end' if s == 'l' else 'start'; dx = (20 if c['slug'] == current else 12) * (-1 if s == 'l' else 1)
        pins += f'<a href="{url("city-" + c["slug"], l)}" class="pin{" cur" if c["slug"] == current else ""}" data-city="{c["slug"]}"><circle class="hit" cx="{x:.0f}" cy="{y:.0f}" r="18"/><circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="6"/><text x="{x + dx:.0f}" y="{y + 5:.0f}" text-anchor="{a}">{c[l]}</text></a>'
    lab = P(l)('Map of the Netherlands with the cities where we search most', 'Kaart van Nederland met de steden waar we het meest zoeken')
    return f'<svg class="nlmap" viewBox="-20 0 520 556" role="group" aria-label="{lab}"><g class="land">{PROV}</g>{pins}</svg>'
def eur(n, l): return '€ ' + (f'{n:,}' if l == 'en' else f'{n:,}'.replace(',', '.'))
def m2(c, l): return '€ ' + (c['m2'] if l == 'en' else c['m2'].replace('.', ','))

def home(l):
    t = P(l); R = '#register'
    checks = [(t('Who owns the home', 'Wie de eigenaar is'), t('We check that the person offering the home owns it or may rent it out. Ownership is recorded in the public land registry.', 'We controleren of de aanbieder de eigenaar is of de woning mag verhuren. Eigendom staat in het openbare Kadaster.'), 'https://www.kadaster.nl/', 'Kadaster'),
              (t('Where your money goes', 'Waar je geld naartoe gaat'), t('The name on the bank account should match the landlord. If it does not, you hear it from us before any money moves.', 'De naam bij de rekening hoort bij de verhuurder te passen. Klopt dat niet, dan hoor je het van ons voordat er geld verhuist.'), 'https://www.fraudehelpdesk.nl/campagnes/een-dak-boven-je-hoofd-of-van-je-centen-beroofd/', 'Fraudehelpdesk'),
              (t('Whether the rent is allowed', 'Of de huur mag'), t('We compare the basic rent with the legal limits for its segment. For 2026, the free sector starts above € 1,228.07 a month or 187 points.', 'We leggen de kale huur naast de wettelijke grenzen. In 2026 begint de vrije sector boven € 1.228,07 per maand of bij 187 punten.'), 'https://www.rijksoverheid.nl/onderwerpen/huurwoning-zoeken/vraag-en-antwoord/wat-is-het-verschil-tussen-een-sociale-huurwoning-een-middenhuurwoning-en-een-huurwoning-in-de-vrije-sector', 'Rijksoverheid'),
              (t('What the deposit is', 'Hoe hoog de borg is'), t('At most two months’ basic rent for leases signed since 1 July 2023, returned within 14 days, or 30 days if costs are deducted.', 'Maximaal twee maanden kale huur bij contracten sinds 1 juli 2023. Je krijgt die binnen 14 dagen terug, of binnen 30 dagen als er kosten af gaan.'), 'https://www.rijksoverheid.nl/vraag-en-antwoord/woning-huren/woning-huren-waarborgsom', 'Rijksoverheid'),
              (t('What the lease really says', 'Wat het contract echt zegt'), t('We read it with you and explain unusual or one-sided clauses in plain language.', 'We lezen het met je door en leggen ongebruikelijke of eenzijdige bepalingen in gewone taal uit.'), 'https://www.volkshuisvestingnederland.nl/onderwerpen/huren-en-wonen/wet-goed-verhuurderschap/voor-huurders', 'Volkshuisvesting Nederland')]
    faq = [(t('What does Property Direct do?', 'Wat doet Property Direct?'), t('We are a property agency in the Netherlands. We find rental homes on behalf of tenants, and we guide people who want to buy or sell. You have one contact person from start to finish.', 'Wij zijn een vastgoedkantoor in Nederland. We zoeken huurwoningen namens huurders en begeleiden mensen die willen kopen of verkopen. Je hebt van begin tot eind één contactpersoon.')),
           (t('What does it cost to find a rental home?', 'Wat kost het om een huurwoning te laten zoeken?'), t('Our fee is 1.5 times your total monthly rent, plus 21% VAT. If you sign our mandate by 31 January 2027, it is 1 time your total monthly rent, plus 21% VAT. If we do not find your home, you pay nothing.', 'Ons tarief is 1,5 keer je totale maandhuur, plus 21% btw. Teken je onze opdracht uiterlijk 31 januari 2027, dan is het 1 keer je totale maandhuur, plus 21% btw. Vinden we geen woning, dan betaal je niets.')),
           (t('When do I pay?', 'Wanneer betaal ik?'), t('When you collect the keys on your first day. Nothing when you register, nothing for the mandate and nothing while we search.', 'Als je op je eerste dag de sleutels ophaalt. Niets bij je aanmelding, niets voor de opdracht en niets terwijl we zoeken.')),
           (t('Do landlords pay you too?', 'Betalen verhuurders jullie ook?'), t('No. When we search for a tenant we work only for that tenant. We accept no payment from the landlord.', 'Nee. Als we voor een huurder zoeken, werken we alleen voor die huurder. Van de verhuurder nemen we geen betaling aan.')),
           (t('How long does it take?', 'Hoelang duurt het?'), t('That depends on the city, your budget and how flexible you are, so we do not promise a date. You always know where your search stands.', 'Dat hangt af van de stad, je budget en hoe flexibel je bent. We beloven daarom geen datum. Je weet wel altijd hoe je zoektocht ervoor staat.')),
           (t('Can I search from abroad?', 'Kan ik vanuit het buitenland zoeken?'), t('Yes. Everything up to the keys can be arranged remotely, and we work in English and Dutch.', 'Ja. Alles tot aan de sleutel kan op afstand, en we werken in het Nederlands en Engels.')),
           (t('What is the mandate?', 'Wat is de opdracht?'), t('The written agreement in which you ask us to search for you. We start once you have signed it. Registering on this website is not a mandate.', 'De schriftelijke afspraak waarin je ons vraagt om voor je te zoeken. We beginnen als je die hebt getekend. Aanmelden op deze website is nog geen opdracht.')),
           (t('Can I cancel?', 'Kan ik annuleren?'), t('Yes, at any time before you sign a lease, free of charge. As a consumer you also have a 14-day right of withdrawal.', 'Ja, op elk moment voordat je een huurcontract tekent, en zonder kosten. Als consument heb je ook 14 dagen bedenktijd.'))]
    svc = {"@type": "Service", "@id": SITE + "/#rental-search", "name": t('Rental home search', 'Huurwoning zoeken'), "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"},
           "offers": [{"@type": "Offer", "description": t('1.5 times the total monthly rent plus 21% VAT, payable only on success', '1,5 keer de totale maandhuur plus 21% btw, alleen bij succes')}, {"@type": "Offer", "description": t('New Year offer: 1 time the total monthly rent plus 21% VAT', 'Nieuwjaarsactie: 1 keer de totale maandhuur plus 21% btw'), "validThrough": "2027-01-31"}]}
    steps = [(t('Tell us what you need', 'Vertel wat je zoekt'), t('City, budget and date. It takes a minute and costs nothing.', 'Stad, budget en datum. Het kost een minuut en verder niets.')),
             (t('We agree it in writing', 'We leggen het vast'), t('We call to go through your wishes. Once you sign the mandate, we start.', 'We bellen om je wensen door te nemen. Als je de opdracht tekent, beginnen we.')),
             (t('We search and plan viewings', 'We zoeken en plannen bezichtigingen'), t('You only see homes that fit. We arrange the appointments.', 'Je ziet alleen woningen die passen. Wij regelen de afspraken.')),
             (t('You sign and get the keys', 'Jij tekent en krijgt de sleutels'), t('We check the lease with you. You pay us when you have the keys.', 'We controleren samen het contract. Je betaalt ons als je de sleutels hebt.'))]
    row = ''.join(f'<li><a href="{url("city-" + c["slug"], l)}" data-city="{c["slug"]}"><span>{c[l]}</span><small>{c["lead"][t.i]}</small></a></li>' for c in CITIES)
    body = f'''<section class="hero">
<div class="hero-media" aria-hidden="true"><picture><source type="image/avif" srcset="/assets/media/hero-4-poster-800.avif 800w, /assets/media/hero-4-poster.avif 1280w" sizes="100vw"><img src="/assets/media/hero-4-poster-800.webp" srcset="/assets/media/hero-4-poster-800.webp 800w, /assets/media/hero-4-poster.webp 1280w" sizes="100vw" width="1280" height="720" alt="" fetchpriority="high"></picture><video id="hero-video" muted loop playsinline preload="none" tabindex="-1" disablepictureinpicture></video></div>
<div class="wrap hero-in"><h1>{t('Property,<br>taken care of.', 'Vastgoed,<br>goed geregeld.')}</h1>
<p>{t('A personal property agency for the whole of the Netherlands. We find your home, check the contract and stay with you until you have the keys.', 'Een persoonlijk vastgoedkantoor voor heel Nederland. We vinden je woning, controleren het contract en blijven erbij tot je de sleutels hebt.')}</p></div>
<button class="pause" type="button" aria-pressed="false" hidden data-pause="{t('Pause video', 'Pauzeer video')}" data-play="{t('Play video', 'Speel video af')}">{t('Pause video', 'Pauzeer video')}</button>
</section>
<div class="wrap finder-w"><form class="finder" id="finder" action="{R}">
<p class="sent">{t("I’m looking for", 'Ik zoek')} <label><span class="sr">{t('Type of home', 'Soort woning')}</span><select name="op_zoek_naar"><option value="">{t('a home', 'een woning')}</option><option value="Kamer">{t('a room', 'een kamer')}</option><option value="Studio">{t('a studio', 'een studio')}</option><option value="Appartement">{t('an apartment', 'een appartement')}</option><option value="Huis">{t('a house', 'een huis')}</option></select></label> in <label><span class="sr">{t('City', 'Stad')}</span><select name="regio"><option value="{t('Anywhere in the Netherlands', 'Heel Nederland')}">{t('any Dutch city', 'heel Nederland')}</option>{''.join(f'<option>{c[l]}</option>' for c in CITIES)}<option value="">{t('another place', 'een andere plaats')}</option></select></label>{t(', on', ', voor')} <label><span class="sr">{t('Budget per month', 'Budget per maand')}</span><select name="budget"><option value="">{t('any budget', 'elk budget')}</option><option value="Tot € 800">{t('up to € 800', 'maximaal € 800')}</option><option value="€ 800 – € 1.200">{t('up to € 1,200', 'maximaal € 1.200')}</option><option value="€ 1.200 – € 1.800">{t('up to € 1,800', 'maximaal € 1.800')}</option><option value="€ 1.800 – € 2.500">{t('up to € 2,500', 'maximaal € 2.500')}</option><option value="€ 2.500+">{t('€ 2,500 or more', '€ 2.500 of meer')}</option></select></label>.</p>
<button class="btn" type="submit">{t('Find my home', 'Vind mijn woning')}</button></form></div>

<section class="sec intro"><div class="wrap split"><h2>{t('One team for every move you make.', 'Eén team voor elke stap in vastgoed.')}</h2><p class="big">{t('Property is personal, and often urgent. That is why you get one contact person who knows your situation, a network that reaches further than the listing sites, and clear agreements from day one.', 'Vastgoed is persoonlijk, en vaak heeft het haast. Daarom krijg je één contactpersoon die je situatie kent, een netwerk dat verder reikt dan de woningsites en vanaf dag één duidelijke afspraken.')}</p></div>
<div class="wrap duo">
<a class="tile" href="{R}">{pic('still-door', t('A key being turned in a front door', 'Een sleutel in een voordeur'), '(min-width:900px) 55vw, 100vw')}<div><h3>{t('Finding a rental home', 'Een huurwoning vinden')}</h3><p>{t('For students, young professionals and expats, across the country.', 'Voor studenten, young professionals en expats, door het hele land.')}</p></div></a>
<a class="tile" href="{url('buy', l)}">{pic('band-canal', t('A row of Dutch canal houses', 'Een rij Nederlandse grachtenpanden'), '(min-width:900px) 40vw, 100vw', 1600, 800, 1600, 900)}<div><h3>{t('Buying, selling and advice', 'Kopen, verkopen en advies')}</h3><p>{t('Personal guidance when the next step is a bigger one.', 'Persoonlijke begeleiding als de volgende stap een grotere is.')}</p></div></a>
</div>
<div class="wrap"><ul class="who">{''.join(f'<li><a href="{url(k, l)}"><h3>{A["name"][t.i]}</h3><p>{A["card"][t.i]}</p></a></li>' for k, A in AUD.items())}</ul></div></section>

<section class="sec how" id="how"><div class="wrap"><h2>{t('From first message to front door', 'Van eerste bericht tot voordeur')}</h2>
<ol class="steps">{''.join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h, p in steps)}</ol></div></section>

<section class="sec fee" id="fee"><div class="wrap fee-g"><div>
<h2>{t('You pay when you have the keys', 'Je betaalt als je de sleutels hebt')}</h2>
<p class="big">{t('No registration fee and nothing upfront. If we do not find your home, you owe us nothing.', 'Geen inschrijfkosten en niets vooraf. Vinden we geen woning, dan ben je ons niets schuldig.')}</p>
<div class="offer on-promo"><h3>{t('Half a month’s rent off', 'Een halve maand huur korting')}</h3><p>{t('To give students and young professionals a good start to the year, our fee is 1 month’s rent instead of 1.5. It applies to every mandate signed by 31 January 2027.', 'Om studenten en young professionals een goede start van het jaar te geven, is ons tarief 1 maand huur in plaats van 1,5. Dat geldt voor elke opdracht die uiterlijk 31 januari 2027 is getekend.')}</p></div>
<ul class="plain"><li>{t('A home you found yourself is always free of charge.', 'Een woning die je zelf vindt, kost je bij ons niets.')}</li><li>{t('We work only for you. The landlord pays us nothing.', 'We werken alleen voor jou. De verhuurder betaalt ons niets.')}</li><li>{t('You have a 14-day right of withdrawal.', 'Je hebt 14 dagen bedenktijd.')}</li></ul></div>
<div class="calc" id="calc" data-lang="{l}"><label for="rent">{t('Your total monthly rent', 'Je totale maandhuur')}</label><output class="rentv" for="rent">{t('€ 1,000', '€ 1.000')}</output>
<input id="rent" type="range" min="500" max="4000" step="50" value="1000">
<dl><div class="on-promo"><dt>{t('Usual fee, 1.5 months', 'Normaal tarief, 1,5 maand')}</dt><dd><s data-o="usual">{t('€ 1,500', '€ 1.500')}</s></dd></div>
<div><dt><span class="on-promo">{t('Your fee now, 1 month', 'Jouw tarief nu, 1 maand')}</span><span class="off-promo">{t('Fee, 1.5 months', 'Tarief, 1,5 maand')}</span></dt><dd data-o="fee">{t('€ 1,000', '€ 1.000')}</dd></div><div><dt>{t('VAT, 21%', 'Btw, 21%')}</dt><dd data-o="vat">€ 210</dd></div></dl>
<div class="tot"><span>{t('Total, only on success', 'Totaal, alleen bij succes')}</span><output data-o="total" for="rent">{t('€ 1,210', '€ 1.210')}</output></div></div></div></section>

<section class="sec shield" id="shield"><div class="wrap split-l"><div class="stick"><h2>{t('We check it before you sign', 'Wij controleren voordat jij tekent')}</h2><p class="big">{t('Rental scams are real, and a lease is a long document in a language that may not be yours. These are the five things we always look at.', 'Huurfraude bestaat echt, en een huurcontract is lang. Naar deze vijf dingen kijken we altijd.')}</p><a class="link" href="{url('rental-scams', l)}">{t('How to spot a rental scam', 'Zo herken je huurfraude')}</a></div>
<div class="checks">{''.join(f'<div><h3>{h}</h3><p>{p} <a href="{u}" target="_blank" rel="noopener">{t("Source", "Bron")}: {n}</a></p></div>' for h, p, u, n in checks)}</div></div></section>

<section class="photo">{pic('still-windmill', t('Two cyclists crossing a Dutch street with a windmill in the background', 'Twee fietsers op een Nederlandse straat met een molen op de achtergrond'))}
<div class="wrap"><div class="value"><h2>{t('What clients tell us matters', 'Wat klanten bij ons waarderen')}</h2><dl><div><dt>{t('Speed', 'Snelheid')}</dt><dd>{t('A quick answer, and an appointment before the home is gone.', 'Snel antwoord, en een afspraak voordat de woning weg is.')}</dd></div><div><dt>{t('Clarity', 'Duidelijkheid')}</dt><dd>{t('Knowing what happens next, and what it costs.', 'Weten wat er gaat gebeuren, en wat het kost.')}</dd></div><div><dt>{t('Trust', 'Vertrouwen')}</dt><dd>{t('A real person who picks up and checks the details.', 'Een echt mens die opneemt en de details controleert.')}</dd></div></dl><p class="small">{t('This is our own summary, not a set of reviews. We keep our clients’ names and addresses private.', 'Dit is onze eigen samenvatting, geen reviews. Namen en adressen van klanten houden we privé.')}</p></div></div></section>

<section class="sec cities" id="cities"><div class="wrap split-l"><div><h2>{t('From Groningen to Maastricht', 'Van Groningen tot Maastricht')}</h2><p class="big">{t('We search in the whole country, for every type of home. Pick your city, or tell us where you want to go.', 'We zoeken in het hele land, voor elk type woning. Kies je stad, of vertel ons waar je heen wilt.')}</p><ul class="clist lead">{row}</ul><a class="link" href="{url('budget', l)}">{t('See what your budget gets you in 24 cities', 'Zie wat je met jouw budget huurt in 24 steden')}</a></div>{nlmap(l)}</div></section>

<section class="sec reg" id="register"><div class="wrap split-l"><div class="stick"><h2>{t('Tell us about your next home', 'Vertel ons over je volgende woning')}</h2><p class="big">{t('Three short steps. Free, and without obligation. You hear from us within one working day.', 'Drie korte stappen. Gratis en vrijblijvend. Je hoort binnen één werkdag van ons.')}</p></div>{rent_form(l)}</div></section>

<section class="sec" id="faq"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2><a class="link" href="{url('guides', l)}">{t('Read our moving guides', 'Lees onze verhuisgidsen')}</a></div>{faq_html(faq)}</div></section>'''
    page('home', l, t('Property Direct | Rental agency and property advisers in the Netherlands', 'Property Direct | Aanhuurmakelaar en vastgoedadvies in Nederland'),
         t('We find your room, studio, apartment or house anywhere in the Netherlands, from Groningen to Maastricht. No cure, no pay. Also for buying and selling.', 'Wij vinden je kamer, studio, appartement of huis in heel Nederland, van Groningen tot Maastricht. No cure, no pay. Ook voor kopen en verkopen.'),
         body, [svc, faq_ld(faq)], True, preload='<link rel="preload" as="image" type="image/avif" imagesrcset="/assets/media/hero-4-poster-800.avif 800w, /assets/media/hero-4-poster.avif 1280w" imagesizes="100vw" fetchpriority="high">\n')

from audiences import AUD
def audience(k, l):
    t = P(l); i = t.i; A = AUD[k]; n = A['name'][i]
    faq = [(q[i], a[i]) for q, a in A['faq']]
    row = ''.join(f'<li><a href="{url("city-" + c["slug"], l)}"><span>{c[l]}</span><b>{eur(c["rent"], l)}</b></a></li>' for c in CITIES if c['slug'] in A['cities'])
    body = sub_hero(A['h'][i], A['p'][i], A['img'], A['alt'][i]) + f'''
<section class="sec"><div class="wrap"><h2>{A['points_h'][i]}</h2><div class="areas">{''.join(f'<div><h3>{h[i]}</h3><p>{p[i]}</p></div>' for h, p in A['points'])}</div></div></section>
<section class="sec soft"><div class="wrap split-l"><div class="stick"><h2>{A['cities_h'][i]}</h2><p class="big">{A['cities_p'][i]}</p></div><div><ul class="clist near">{row}</ul><p class="small">{t('Median asking rent per month, all home types, Q3 2026.', 'Mediane vraaghuur per maand, alle soorten woningen, Q3 2026.')} <a href="{SOURCE}" target="_blank" rel="noopener">{t('Source', 'Bron')}: Rent.nl Huurindex</a></p><a class="link" href="{url('budget', l)}">{t('Compare 24 cities by budget', 'Vergelijk 24 steden op budget')}</a></div></div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2><a class="link" href="{url(A['guide'], l)}">{GUIDES[A['guide']][0][i]}</a></div>{faq_html(faq)}</div></section>
<section class="sec reg cta"><div class="wrap"><h2>{t('Shall we start looking?', 'Zullen we gaan zoeken?')}</h2><p class="big">{t('Tell us what you need. It takes a minute, costs nothing and you hear from us within one working day.', 'Vertel wat je zoekt. Het kost een minuut en verder niets. Je hoort binnen één werkdag van ons.')}</p><a class="btn" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>'''
    page(k, l, A['title'][i], A['desc'][i], body, [{"@type": "Service", "name": A['h'][i], "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"}, "audience": {"@type": "Audience", "audienceType": n}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (n, url(k, l))])])

def sub_hero(h, p, img=None, alt=''):
    return f'<section class="shero{" has" if img else ""}"><div class="wrap"><h1>{h}</h1><p class="big">{p}</p></div>{("<div class=" + chr(34) + "wrap shero-i" + chr(34) + ">" + (pic(img, alt, lazy=False) if img.startswith('still') else pic(img, alt, '100vw', 1600, 800, 1600, 900, lazy=False)) + "</div>") if img else ""}</section>'

def buy(l):
    t = P(l)
    faq = [(t('What does it cost?', 'Wat kost het?'), t('We make a personal proposal, because no two properties are the same. You know the price before you decide anything.', 'We maken een persoonlijk voorstel, want geen twee woningen zijn gelijk. Je kent de prijs voordat je iets beslist.')),
           (t('Do you work for the buyer and the seller at the same time?', 'Werken jullie tegelijk voor koper en verkoper?'), t('Not in the same transaction. We represent one side, so it is always clear whose interests come first.', 'Niet bij dezelfde transactie. We staan aan één kant, zodat altijd duidelijk is wiens belang vooropstaat.')),
           (t('Do you arrange mortgages?', 'Regelen jullie hypotheken?'), t('No. For a mortgage you need a licensed adviser. We are happy to work alongside yours.', 'Nee. Voor een hypotheek heb je een adviseur met vergunning nodig. We werken graag samen met die van jou.')),
           (t('Do you work outside the big cities?', 'Werken jullie ook buiten de grote steden?'), t('Yes, we take requests from anywhere in the Netherlands.', 'Ja, we nemen aanvragen aan uit heel Nederland.'))]
    body = sub_hero(t('For the bigger move', 'Voor de grotere stap'), t('Buying or selling a home is one of the largest decisions you make. We help you prepare, compare and decide, with one contact person throughout.', 'Een woning kopen of verkopen is een van de grootste beslissingen die je neemt. We helpen je voorbereiden, vergelijken en beslissen, met steeds dezelfde contactpersoon.'), 'story-day', t('Tall old houses along a canal in Amsterdam', 'Hoge oude huizen langs een gracht in Amsterdam')) + f'''
<section class="sec"><div class="wrap thirds">
<div><h2>{t('Buying', 'Kopen')}</h2><p>{t('We turn your wishes into a clear search, view homes with a critical eye and help you decide what a property is worth to you.', 'We maken van je wensen een gerichte zoektocht, kijken kritisch mee bij bezichtigingen en helpen je bepalen wat een woning je waard is.')}</p></div>
<div><h2>{t('Selling', 'Verkopen')}</h2><p>{t('We talk through timing, price and presentation, and bring your home to the attention of the right people.', 'We bespreken timing, prijs en presentatie, en brengen je woning onder de aandacht van de juiste mensen.')}</p></div>
<div><h2>{t('Advice', 'Advies')}</h2><p>{t('Rent or buy, keep or sell, now or later. Sometimes an honest conversation is what you need first.', 'Huren of kopen, houden of verkopen, nu of later. Soms heb je eerst een eerlijk gesprek nodig.')}</p></div></div></section>
<section class="sec reg" id="request"><div class="wrap split-l"><div class="stick"><h2>{t('Tell us your plans', 'Vertel ons je plannen')}</h2><p class="big">{t('Two short steps. We call you within one working day, and the first conversation is free.', 'Twee korte stappen. We bellen je binnen één werkdag en het eerste gesprek is gratis.')}</p></div>{buy_form(l)}</div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2></div>{faq_html(faq)}</div></section>'''
    page('buy', l, t('Buying or selling a home in the Netherlands | Property Direct', 'Woning kopen of verkopen | Aankoop- en verkoopmakelaar Property Direct'),
         t('Personal guidance for buying or selling a home anywhere in the Netherlands. One contact person, a clear proposal and a free first conversation.', 'Persoonlijke begeleiding bij het kopen of verkopen van je woning, in heel Nederland. Eén contactpersoon, een helder voorstel en een gratis eerste gesprek.'),
         body, [{"@type": "Service", "name": t('Buying and selling guidance', 'Aankoop- en verkoopbegeleiding'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (t('Buying and selling', 'Kopen en verkopen'), url('buy', l))])])

def cities(l):
    t = P(l)
    rows = ''.join(f'<tr><th scope="row"><a href="{url("city-" + c["slug"], l)}">{c[l]}</a></th><td>{eur(c["rent"], l)}</td><td>{m2(c, l)}</td></tr>' for c in CITIES)
    body = sub_hero(t('Renting in the Netherlands, city by city', 'Huren in Nederland, stad voor stad'), t('What a home costs, which neighbourhoods suit you and where to look when your first choice is full.', 'Wat een woning kost, welke buurten bij je passen en waar je kijkt als je eerste keus vol zit.')) + f'''
<section class="sec tight"><div class="wrap split-l"><div><table class="tbl"><caption>{t('Asking rents for newly offered homes, third quarter of 2026', 'Vraaghuren van nieuw aangeboden woningen, derde kwartaal van 2026')}</caption><thead><tr><th scope="col">{t('City', 'Stad')}</th><th scope="col">{t('Median rent', 'Mediane huur')}</th><th scope="col">{t('Average per m²', 'Gemiddeld per m²')}</th></tr></thead><tbody>{rows}</tbody></table><p class="small"><a href="{SOURCE}" target="_blank" rel="noopener">{t('Source', 'Bron')}: Rent.nl Huurindex, Q3 2026</a>. {t('Includes rooms, studios and homes of every size on offer, so compare the price per m² as well.', 'Het gaat om woningen van elk formaat in het aanbod, dus vergelijk ook de prijs per m².')}</p><a class="link" href="{url('budget', l)}">{t('Compare 24 cities by budget', 'Vergelijk 24 steden op budget')}</a></div>{nlmap(l)}</div></section>
<section class="sec reg cta"><div class="wrap"><h2>{t('Is your city not listed?', 'Staat jouw stad er niet bij?')}</h2><p class="big">{t('We search in the whole country. Tell us where you want to live.', 'We zoeken in het hele land. Vertel ons waar je wilt wonen.')}</p><a class="btn" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>'''
    body = body.replace(t('Includes rooms, studios and homes of every size on offer, so compare the price per m² as well.', '\0'), 'Homes differ in size per city, so compare the price per m² as well.')
    page('cities', l, t('Rent prices per city in the Netherlands (Q3 2026) | Property Direct', 'Huurprijzen per stad in Nederland (Q3 2026) | Property Direct'),
         t('Median asking rents and prices per m² in ten Dutch cities, with neighbourhood tips from Property Direct.', 'Mediane vraaghuren en prijzen per m² in tien Nederlandse steden, met buurttips van Property Direct.'),
         body, [crumbs(l, [('Property Direct', url('home', l)), (t('Cities', 'Steden'), url('cities', l))]), {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c[l], "url": SITE + url('city-' + c['slug'], l)} for i, c in enumerate(CITIES)]}])

def city(c, l):
    t = P(l); n = c[l]; i = t.i; r = c['rent']
    near = sorted([x for x in CITIES if x is not c], key=lambda x: (x['lat'] - c['lat']) ** 2 * 2.6 + (x['lon'] - c['lon']) ** 2)[:3]
    faq = [(t(f'What is the average rent in {n}?', f'Wat is de gemiddelde huur in {n}?'), t(f'The median asking rent for newly offered homes in {n} was {eur(r, l)} a month in the third quarter of 2026, or {m2(c, l)} per square metre on average, according to the Rent.nl Huurindex.', f'De mediane vraaghuur van nieuw aangeboden woningen in {n} was {eur(r, l)} per maand in het derde kwartaal van 2026, gemiddeld {m2(c, l)} per vierkante meter, volgens de Rent.nl Huurindex.')),
           (t(f'Who can help me find a rental home in {n}?', f'Wie helpt me een huurwoning te vinden in {n}?'), t(f'Property Direct searches in {n} on behalf of the tenant. We propose homes, plan the viewings and check the lease with you. If we do not find your home, you pay nothing.', f'Property Direct zoekt in {n} namens de huurder. We stellen woningen voor, plannen de bezichtigingen en controleren samen met jou het huurcontract. Vinden we geen woning, dan betaal je niets.')),
           (t(f'What does a rental agent in {n} cost?', f'Wat kost een aanhuurmakelaar in {n}?'), t(f'With us, 1.5 times your total monthly rent plus 21% VAT, payable when you collect the keys. For mandates signed by 31 January 2027 it is 1 time the monthly rent plus VAT.', f'Bij ons 1,5 keer je totale maandhuur plus 21% btw, te betalen als je de sleutels ophaalt. Voor opdrachten die uiterlijk 31 januari 2027 zijn getekend, is het 1 keer de maandhuur plus btw.'))]
    body = f'''<section class="shero cityh"><div class="wrap split-l"><div><nav class="crumb" aria-label="{t('Breadcrumb', 'Kruimelpad')}"><a href="{url('cities', l)}">{t('Cities', 'Steden')}</a></nav><h1>{t('Find a rental home in', 'Een huurwoning vinden in')} {n}</h1><p class="big">{c['lead'][i]}</p><a class="btn" href="{url('home', l)}?{'city' if l == 'en' else 'stad'}={n.replace(' ', '%20')}#register">{t('Search in', 'Zoeken in')} {n}</a>
<dl class="nums"><div><dt>{t('Median asking rent', 'Mediane vraaghuur')}</dt><dd>{eur(r, l)}</dd></div><div><dt>{t('Average per m²', 'Gemiddeld per m²')}</dt><dd>{m2(c, l)}</dd></div></dl><p class="small">{t('Per month, newly offered homes, Q3 2026.', 'Per maand, nieuw aangeboden woningen, Q3 2026.')} <a href="{SOURCE}" target="_blank" rel="noopener">{t('Source', 'Bron')}: Rent.nl Huurindex</a></p></div>{nlmap(l, c['slug'])}</div></section>
<section class="sec"><div class="wrap split"><h2>{t('The market in', 'De woningmarkt in')} {n}</h2><div><p class="big">{c['about'][i]}</p><p>{t('Who looks for a home here:', 'Wie zoekt hier een woning:')} {c['who'][i][0].lower() if (l == 'nl' and c['who'][i].split()[0] not in ('Diplomaten,',)) else c['who'][i][0].lower()}{c['who'][i][1:]}</p></div></div></section>
<section class="sec soft"><div class="wrap"><h2>{t('Neighbourhoods to know', 'Buurten om te kennen')}</h2><div class="areas">{''.join(f'<div><h3>{a[0]}</h3><p>{a[1 + i]}</p></div>' for a in c['areas'])}</div><p class="tip"><strong>{t('Our tip.', 'Onze tip.')}</strong> {c['tip'][i]}</p></div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Questions about renting in', 'Vragen over huren in')} {n}</h2><a class="link" href="{url('rental-contract', l)}">{t('How to read a Dutch lease', 'Zo lees je een huurcontract')}</a></div>{faq_html(faq)}</div></section>
<section class="sec soft tight"><div class="wrap"><h2>{t('Compare with other cities', 'Vergelijk met andere steden')}</h2><ul class="clist near">{''.join(f'<li><a href="{url("city-" + x["slug"], l)}"><span>{x[l]}</span><b>{eur(x["rent"], l)}</b></a></li>' for x in near)}</ul></div></section>'''
    page('city-' + c['slug'], l, t(f'Rent in {n}: apartment, studio or room | Property Direct', f'Huurwoning {n}: appartement, studio of kamer | Property Direct'),
         t(f'Looking for a rental home in {n}? Median asking rent {eur(r, l)}. We search, plan viewings and check your lease. No cure, no pay.', f'Huurwoning zoeken in {n}? Mediane vraaghuur {eur(r, l)}. Wij zoeken, plannen bezichtigingen en controleren je contract. No cure, no pay.'),
         body, [{"@type": "Service", "name": t(f'Rental home search in {n}', f'Huurwoning zoeken in {n}'), "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "City", "name": n}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (t('Cities', 'Steden'), url('cities', l)), (n, url('city-' + c['slug'], l))])])

GUIDES = {'budget': (('What your budget rents in 24 Dutch cities', 'Wat je met jouw budget huurt in 24 steden'), ('The same amount gets you a very different home in Assen, Tilburg or Haarlem. Compare them side by side.', 'Met hetzelfde bedrag huur je in Assen, Tilburg of Haarlem een heel andere woning. Vergelijk ze naast elkaar.'), ('Median asking rent, price per m² and the space you get for € 1,000 in 24 Dutch cities, third quarter of 2026.', 'Mediane vraaghuur, prijs per m² en hoeveel ruimte je krijgt voor € 1.000 in 24 Nederlandse steden, derde kwartaal van 2026.')),
          'agent-fees': (('What does a rental agent cost, and when do you pay?', 'Wat kost een aanhuurmakelaar, en wanneer betaal je?'), ('When an agent may charge a tenant, when not, and what we charge ourselves.', 'Wanneer een makelaar een huurder iets mag rekenen, wanneer niet, en wat wij zelf vragen.'), ('When a Dutch rental agent may charge you a fee, when not, how to reclaim it, and what Property Direct costs.', 'Wanneer je bemiddelingskosten betaalt, wanneer niet, hoe je ze terugvraagt en wat Property Direct kost.')),
          'rental-scams': (('How to spot a rental scam', 'Zo herken je huurfraude'), ('Rental scams target people in a hurry, often newcomers. A few calm checks before you pay go a long way.', 'Huurfraude richt zich op mensen met haast, vaak nieuwkomers. Een paar rustige controles voordat je betaalt helpen enorm.'), ('Checks that help you spot a rental scam in the Netherlands, and the rules that protect you.', 'Controles waarmee je huurfraude herkent, en de huurregels die jou beschermen.')),
          'rental-contract': (('How to read a Dutch rental contract', 'Zo lees je een huurcontract'), ('What to look at before you sign, based on official information from the Dutch government.', 'Waar je op let voordat je tekent, op basis van officiële informatie van de overheid.'), ('What belongs in a Dutch lease: allowed costs, deposit rules and the 2026 rent segments.', 'Wat er in een huurcontract hoort: toegestane kosten, borgregels en de huursegmenten van 2026.')),
          'first-week': (('Your first week in your new home', 'Je eerste week in je nieuwe huis'), ('The things to arrange in the first days after signing, in a sensible order.', 'Wat je in de eerste dagen na het tekenen regelt, in een handige volgorde.'), ('Registration, BSN, DigiD, health insurance and energy: your first week in the Netherlands.', 'Inschrijven, BSN, DigiD, zorgverzekering en energie: je eerste week geregeld.'))}
LEGAL = {'terms': ('Terms and conditions', 'Algemene voorwaarden'), 'privacy': ('Privacy policy', 'Privacybeleid'), 'mandate': ('Mandate and cancellation', 'Opdracht en annuleren')}
def market(l):
    t = P(l); i = t.i; out = ''; link = {c['nl']: c['slug'] for c in CITIES}
    for lo, hi, h in ((0, 1000, t('Median rent under € 1,000', 'Mediane huur onder € 1.000')), (1000, 1500, t('Median rent from € 1,000 to € 1,500', 'Mediane huur van € 1.000 tot € 1.500')), (1500, 9999, t('Median rent above € 1,500', 'Mediane huur boven € 1.500'))):
        rows = ''.join(f'<tr><th scope="row">' + (f'<a href="{url("city-" + link[m[1]], l)}">{m[i]}</a>' if m[1] in link else m[i]) + f'</th><td>{eur(m[2], l)}</td><td>€ {f"{m[3]:.2f}" if l == "en" else f"{m[3]:.2f}".replace(".", ",")}</td><td>{1000 / m[3]:.0f} m²</td></tr>' for m in sorted(MARKET, key=lambda m: m[2]) if lo <= m[2] < hi)
        out += f'<h2>{h}</h2><table class="tbl"><thead><tr><th scope="col">{t("City", "Stad")}</th><th scope="col">{t("Median", "Mediaan")}</th><th scope="col">{t("Per m²", "Per m²")}</th><th scope="col">{t("For € 1,000", "Voor € 1.000")}</th></tr></thead><tbody>{rows}</tbody></table>'
    return out
def doc(name, l):
    s = open(os.path.join(HERE, 'docs', f'{name}.{l}.html'), encoding='utf-8').read().replace('{{MARKET}}', market(l))
    for k in LEGAL: s = s.replace(f'href="{k}.html"', f'href="{url(k, l)}"')
    return s
def docs(l):
    t = P(l); i = t.i
    cards = ''.join(f'<li><a href="{url(k, l)}"><h2>{g[0][i]}</h2><p>{g[1][i]}</p></a></li>' for k, g in GUIDES.items())
    page('guides', l, t('Guides to renting in the Netherlands | Property Direct', 'Gidsen over huren in Nederland | Property Direct'), t('Plain-language guides on rental scams, Dutch leases and your first week, checked against official sources.', 'Begrijpelijke gidsen over huurfraude, huurcontracten en je eerste week, getoetst aan officiële bronnen.'),
         sub_hero(t('Move with confidence', 'Goed voorbereid verhuizen'), t('Short guides, checked against official Dutch sources.', 'Korte gidsen, getoetst aan officiële Nederlandse bronnen.'), 'still-street', t('A shopping street with old Dutch houses', 'Een winkelstraat met oude Nederlandse huizen')) + f'<section class="sec tight"><div class="wrap"><ul class="glist">{cards}</ul></div></section>',
         [crumbs(l, [('Property Direct', url('home', l)), (t('Guides', 'Gidsen'), url('guides', l))])])
    for k, g in GUIDES.items():
        page(k, l, f'{g[0][i]} | Property Direct', g[2][i], sub_hero(g[0][i], g[1][i]) + f'<section class="docs"><div class="wrap"><article class="doc">{doc(k, l)}</article></div></section>',
             [{"@type": "Article", "headline": g[0][i], "description": g[2][i], "inLanguage": l, "dateModified": UPDATED, "author": {"@id": SITE + "/#organization"}, "publisher": {"@id": SITE + "/#organization"}, "image": SITE + "/og-image.png"}, crumbs(l, [('Property Direct', url('home', l)), (t('Guides', 'Gidsen'), url('guides', l)), (g[0][i], url(k, l))])])
    for k, g in LEGAL.items():
        page(k, l, f'{g[i]} | Property Direct', t(f'{g[0]} of Property Direct, in plain language.', f'{g[1]} van Property Direct, in gewone taal.'), sub_hero(g[i], t('Last updated: 22 December 2026', 'Laatst bijgewerkt: 22 december 2026')) + f'<section class="docs"><div class="wrap"><article class="doc">{doc(k, l)}</article></div></section>')

for l in ('en', 'nl'):
    for k in AUD: audience(k, l)
    home(l); buy(l); cities(l); docs(l)
    for c in CITIES: city(c, l)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
for k, (en, nl) in URLS.items():
    for u in (en, nl): sm += f'<url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod><xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/><xhtml:link rel="alternate" hreflang="nl" href="{SITE}{nl}"/></url>\n'
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm + '</urlset>\n')
LAB = {'home': 'Home', 'buy': 'Buying and selling', 'cities': 'Rent prices per city', 'guides': 'Guides', 'students': 'For students', 'professionals': 'For young professionals', 'expats': 'For expats', 'terms': 'Terms and conditions', 'privacy': 'Privacy policy', 'mandate': 'Mandate and cancellation'}
lt = '# Property Direct\n\n> Property agency in the Netherlands. Finds rental homes on behalf of tenants (no cure, no pay) and guides people who buy or sell. Works in English and Dutch, nationwide. KvK ' + KVK + '.\n\n## Key facts\n- Rental search fee: 1.5 times the total monthly rent plus 21% VAT, payable when the tenant collects the keys. For mandates signed by 31 January 2027: 1 time the total monthly rent plus 21% VAT.\n- No registration fee. No home found means no fee. Landlords pay nothing.\n- Buying, selling and advice: personal proposal on request.\n- Works in the whole of the Netherlands, for rooms, studios, apartments and houses at every budget.\n\n## Pages\n'
for k, (en, nl) in URLS.items(): lt += f'- [{LAB.get(k) or (next(c["en"] for c in CITIES if "city-" + c["slug"] == k) + ": renting" if k.startswith("city-") else GUIDES[k][0][0])}]({SITE}{en}) ([Nederlands]({SITE}{nl}))\n'
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write(lt)
print('built', len(URLS) * 2, 'pages')
