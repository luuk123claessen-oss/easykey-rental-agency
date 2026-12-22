#!/usr/bin/env python3
"""Builds every public page of propertydirect.nl, in English (/) and Dutch (/nl/).
Run: python3 scripts/site/build.py   Then commit the generated HTML."""
import os, json, re, html, datetime
from photos import PHOTOS
from services import SVC, WHEN, TYPE
from cities import CITIES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'https://propertydirect.nl'; V = '31'; UPDATED = '2026-12-22'; KVK = '42214689'; TEL = '+31648446160'; TELN = '+31 6 48446160'; NR = {'years': '8+', 'value': ('€5M+', '€5 mln+'), 'partners': '30+'}
PROV = open(os.path.join(HERE, 'provinces.svg.txt')).read()
e = html.escape
MARK = '<svg class="mark" viewBox="0 0 158 120" width="{w}" height="{h}" aria-hidden="true" focusable="false"><path class="mp" d="M16 108 V14 H48 A22 22 0 0 1 48 58 H16"/><path class="md" d="M86 108 V14 H96 A47 47 0 0 1 96 108 Z"/></svg>'
def mark(w=45, h=34): return MARK.format(w=w, h=h)

class P:
    """Page context: picks the language and resolves links."""
    def __init__(s, l): s.l = l; s.i = 0 if l == 'en' else 1
    def __call__(s, en, nl): return (en, nl)[s.i]
def city_slug(c, l): return c.get('nlslug', c['slug']) if l == 'nl' else c['slug']
URLS = {'home': ('/', '/nl/'), 'rentp': ('/renting', '/nl/huurwoning-zoeken'), 'buy': ('/buying', '/nl/kopen'), 'sell': ('/selling', '/nl/verkopen'), 'let': ('/landlords', '/nl/verhuren'), 'links': ('/practical', '/nl/praktisch'), 'cities': ('/rent/', '/nl/huren/'),
        'guides': ('/guides/', '/nl/gidsen/'), 'first-week': ('/guides/first-week', '/nl/gidsen/eerste-week'),
        'rental-contract': ('/guides/rental-contract', '/nl/gidsen/huurcontract'), 'rental-scams': ('/guides/rental-scams', '/nl/gidsen/huurfraude'),
        'agent-fees': ('/guides/rental-agent-fees', '/nl/gidsen/kosten-aanhuurmakelaar'),
        'about': ('/about', '/nl/over-ons'), 'documents': ('/guides/documents-for-renting', '/nl/gidsen/documenten-huurwoning'), 'from-abroad': ('/guides/renting-from-abroad', '/nl/gidsen/huren-vanuit-het-buitenland'),
        'lease-types': ('/guides/permanent-or-temporary-lease', '/nl/gidsen/vast-of-tijdelijk-huurcontract'), 'deposit': ('/guides/rental-deposit', '/nl/gidsen/borg-huurwoning'), 'students': ('/students', '/nl/studenten'), 'professionals': ('/young-professionals', '/nl/young-professionals'), 'expats': ('/expats', '/nl/expats'),
        'terms': ('/terms', '/nl/voorwaarden'), 'privacy': ('/privacy', '/nl/privacy'), 'mandate': ('/mandate', '/nl/opdracht')}
for c in CITIES: URLS['city-' + c['slug']] = ('/rent/' + c['slug'], '/nl/huren/' + city_slug(c, 'nl'))
def url(k, l): return URLS[k][0 if l == 'en' else 1]

def pic(k, l, ratio=1.5, sizes='100vw', lazy=True, cls='', alt=None, widths=(480, 800, 1200, 1800, 2400)):
    """Sharp photo at every size: /img/<id>-<w>x<h>.webp, resized at the source and cached by our own worker."""
    i, by, en, nl = PHOTOS[k][:4]; a = (en if l == 'en' else nl) if alt is None else alt
    src = lambda w: f'/img/{i}-{w}x{round(w / ratio)}.webp'
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{src(800)}" srcset="{", ".join(f"{src(w)} {w}w" for w in widths)}" sizes="{sizes}" width="1200" height="{round(1200 / ratio)}" alt="{e(a)}"'
            + (' loading="lazy"' if lazy else ' fetchpriority="high"') + ' decoding="async">')
def photo_ld(k): return f'{SITE}/img/{PHOTOS[k][0]}-1200x675.webp'

ORG = {"@type": ["RealEstateAgent", "Organization"], "@id": SITE + "/#organization", "name": "Property Direct", "alternateName": "PD Rental Agency",
       "url": SITE + "/", "logo": SITE + "/icon-512.png", "image": SITE + "/og-image.png",
       "identifier": {"@type": "PropertyValue", "propertyID": "KvK", "value": KVK},
       "telephone": TEL, "contactPoint": {"@type": "ContactPoint", "telephone": TEL, "contactType": "customer service", "availableLanguage": ["en", "nl"], "areaServed": "NL"},
       "areaServed": [{"@type": "Country", "name": "Netherlands"}] + [{"@type": "City", "name": c['en']} for c in CITIES],
       "knowsLanguage": ["en", "nl"], "slogan": "Property, taken care of.",
       "description": "Property agency in the Netherlands that searches for rental homes on behalf of tenants, and helps people buy, sell or let. Over 8 years of experience, more than 30 partners, nationwide, in English and Dutch.",
       "knowsAbout": ["Renting in the Netherlands", "Dutch rental contracts", "Rental scams", "Student housing", "Expat housing", "Buying and selling a home in the Netherlands"]}
def faq_ld(items): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
def crumbs(l, trail): return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(trail)]}
def faq_html(items): return '<div class="faq">' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items) + '</div>'

def page(key, l, title, desc, body, ld=(), hero_dark=False, og='og-image.png', preload=''):
    t = P(l); other = 'nl' if l == 'en' else 'en'; u = url(key, l)
    # Google cuts long titles and shows our name separately, so the topic comes first
    if len(title) > 62: title = title.removesuffix(' | Property Direct')
    nav = [(url('rentp', l), t('Rent', 'Huren')), (url('buy', l), t('Buy', 'Kopen')), (url('sell', l), t('Sell', 'Verkopen')), (url('let', l), t('Let', 'Verhuren')),
           (url('cities', l), t('Cities', 'Steden')), (url('guides', l), t('Guides', 'Gidsen')), (url('about', l), t('About us', 'Over ons'))]
    cta = '#register' if key in ('home', 'rentp') else url('home', l) + '#register'
    ctat = t('Find my home', 'Vind mijn woning')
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
<body>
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
<div><h2>{t('Services', 'Diensten')}</h2><ul><li><a href="{url('rentp', l)}">{t('Renting', 'Huren')}</a></li><li><a href="{url('buy', l)}">{t('Buying', 'Kopen')}</a></li><li><a href="{url('sell', l)}">{t('Selling', 'Verkopen')}</a></li><li><a href="{url('let', l)}">{t('Letting, for owners', 'Verhuren, voor eigenaren')}</a></li><li><a href="{url('students', l)}">{t('For students', 'Voor studenten')}</a></li><li><a href="{url('professionals', l)}">{t('For young professionals', 'Voor young professionals')}</a></li><li><a href="{url('expats', l)}">{t('For expats', 'Voor expats')}</a></li><li><a href="{url('links', l)}">{t('Practical links', 'Praktische links')}</a></li></ul></div>
<div class="wide"><h2>{t('Cities', 'Steden')}</h2><ul class="two">{foot_c}</ul></div>
<div><h2>{t('Guides', 'Gidsen')}</h2><ul>{''.join(f'<li><a href="{url(k, l)}">{g[3][t.i]}</a></li>' for k, g in GUIDES.items())}</ul></div>
<div><h2>{t('Company', 'Bedrijf')}</h2><ul><li><a href="{url('about', l)}">{t('About us', 'Over ons')}</a></li><li>Property Direct vof</li><li>KvK {KVK}</li><li><a href="tel:{TEL}">{TELN}</a></li><li><a href="{url('terms', l)}">{t('Terms and conditions', 'Algemene voorwaarden')}</a></li><li><a href="{url('mandate', l)}">{t('Mandate and cancellation', 'Opdracht en annuleren')}</a></li><li><a href="{url('privacy', l)}">Privacy</a></li><li><a href="/assets/media/CREDITS.md">{t('Photo credits', 'Fotocredits')}</a></li></ul></div>
</div>
<p class="copy">© 2026 Property Direct. {t('Photos are for atmosphere and do not show homes on offer.', 'De foto’s zijn sfeerbeelden en tonen geen aangeboden woningen.')}</p>
</div>
</footer>
<div class="dock" id="dock"><a class="btn" href="{cta}">{ctat}</a></div>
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

def contact(l):
    t = P(l)
    return '<div class="two-f">' + field('naam', t('Name', 'Naam'), t, auto='name') + field('email', 'Email' if l == 'en' else 'E-mail', t, 'email', auto='email') + '</div>' + field('telefoon', t('Phone or WhatsApp (optional)', 'Telefoon of WhatsApp (optioneel)'), t, 'tel', False, 'tel') + f'<div class="fld"><label for="f-bericht">{t("Anything else we should know? (optional)", "Nog iets dat we moeten weten? (optioneel)")}</label><textarea id="f-bericht" name="bericht" rows="3"></textarea></div>'
def rent_form(l):
    t = P(l)
    s1 = radios('op_zoek_naar', [('Kamer', t('Room', 'Kamer')), ('Studio', 'Studio'), ('Appartement', t('Apartment', 'Appartement')), ('Huis', t('House', 'Huis'))], t('Type of home', 'Soort woning'), t) + '<div class="two-f">' + field('regio', t('City or region', 'Stad of regio'), t, auto='address-level2', ph=t('A city, or anywhere', 'Een stad, of heel Nederland')) + field('budget', t('Budget per month, all in', 'Budget per maand, alles in'), t) + '</div>' + radios('gewenste_ingangsdatum', [('Zo snel mogelijk', t('As soon as possible', 'Zo snel mogelijk')), ('Binnen 3 maanden', t('Within 3 months', 'Binnen 3 maanden')), ('Later', 'Later')], t('From when?', 'Vanaf wanneer?'), t)
    return shell_form('huren', l, [(t('Your home', 'Je woning'), s1), (t('How can we reach you?', 'Hoe bereiken we je?'), contact(l))],
        t('Property Direct may use my details to contact me and look for a home for me. This is not a mandate yet and costs nothing.', 'Property Direct mag mijn gegevens gebruiken om contact op te nemen en een woning voor me te zoeken. Dit is nog geen opdracht en kost niets.'),
        t('Thank you. We have your request.', 'Bedankt. Je aanvraag is binnen.'), t('We will contact you within one working day.', 'We nemen binnen één werkdag contact met je op.'), 'Nieuwe zoekopdracht via Property Direct website')
def svc_form(k, l):
    t = P(l); i = t.i; F = SVC[k]['form']; op = lambda L: [(v, (en, nl)[i]) for v, en, nl in L]
    ty = op(TYPE) if k != 'let' else [('Kamer', t('Room', 'Kamer')), ('Appartement', t('Apartment', 'Appartement')), ('Huis', t('House', 'Huis')), ('Meerdere soorten', t('Several types', 'Meerdere soorten'))]
    s1 = radios('op_zoek_naar', ty, t('Type of property', 'Soort woning'), t) + field('regio', t('City or region', 'Stad of regio'), t, auto='address-level2')
    if k == 'let': s1 += radios('aantal_woningen', [('1', '1'), ('2 tot 5', t('2 to 5', '2 tot 5')), ('Meer dan 5', t('More than 5', 'Meer dan 5'))], t('How many properties?', 'Hoeveel woningen?'), t)
    if F['price']: s1 += field('prijsklasse', F['price'][i], t, 'text', False)
    s1 += radios('gewenste_ingangsdatum', op(WHEN), t('When?', 'Wanneer?'), t)
    return shell_form(F['kind'], l, [(F['h'][i], s1), (t('How can we reach you?', 'Hoe bereiken we je?'), contact(l))],
        t('Property Direct may use my details to contact me about this request. It costs nothing and commits me to nothing.', 'Property Direct mag mijn gegevens gebruiken om over deze aanvraag contact op te nemen. Het kost niets en verplicht me tot niets.'),
        t('Thank you. We have your request.', 'Bedankt. Je aanvraag is binnen.'), t('We will contact you within one working day.', 'We nemen binnen één werkdag contact met je op.'), F['subject'])

def wa(l, txt=None):
    t = P(l); m = t('Hi Jalal, I have a question about ', 'Hoi Jalal, ik heb een vraag over ')
    from urllib.parse import quote
    return f'<a class="btn wa-in" href="https://wa.me/{TEL[1:]}?text={quote(m)}" target="_blank" rel="noopener">{txt or "WhatsApp"}</a>'
def person(l):
    """The one person people can reach. First name only, no photo: rule from the owner."""
    t = P(l)
    return f'''<div class="person"><p class="p-n"><i aria-hidden="true">J</i><span><strong>Jalal</strong>{t('Your account manager', 'Jouw accountmanager')}</span></p><p>{t('Rather talk to someone straight away? Send Jalal a message or give him a call.', 'Liever direct iemand spreken? Stuur Jalal een bericht of bel hem.')}</p><div class="p-b">{wa(l)}<a class="btn ghost" href="tel:{TEL}">{t('Call', 'Bel')} {TELN}</a></div></div>'''
def figures(l):
    t = P(l)
    f = [(8, '', '+', t('years of experience', 'jaar ervaring')), (5, '€', t('M+', ' mln+'), t('in rental contracts arranged', 'aan huurcontracten geregeld')), (30, '', '+', t('partners in our network', 'partners in ons netwerk')), (12, '', '', t('provinces, so all of the Netherlands', 'provincies, dus heel Nederland'))]
    return f'''<section class="figs" id="figures" aria-label="{t('Property Direct in figures', 'Property Direct in cijfers')}"><div class="wrap"><dl>{''.join(f'<div><dt>{d}</dt><dd data-n="{n}">{a}{n}{b}</dd></div>' for n, a, b, d in f)}</dl></div></section>'''

def nlmap(l, current=None):
    pins = ''
    side = {k: 'l' for k in ('haarlem', 'the-hague', 'rotterdam', 'breda', 'maastricht', 'leeuwarden', 'enschede')}
    for c in CITIES:
        x = (c['lon'] - 3.36) / 3.87 * 448 + 10; y = (53.55 - c['lat']) / 2.80 * 526 + 18
        s = 'l' if c['slug'] == current == 'groningen' else side.get(c['slug'], 'r'); a = 'end' if s == 'l' else 'start'; dx = (20 if c['slug'] == current else 12) * (-1 if s == 'l' else 1)
        pins += f'<a href="{url("city-" + c["slug"], l)}" class="pin{" cur" if c["slug"] == current else ""}" data-city="{c["slug"]}" data-lead="{e(c["lead"][0 if l == "en" else 1])}"><circle class="hit" cx="{x:.0f}" cy="{y:.0f}" r="13"/><circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="6"/><text x="{x + dx:.0f}" y="{y + 5:.0f}" text-anchor="{a}">{c[l]}</text></a>'
    lab = P(l)('Map of the Netherlands with the cities where we search most', 'Kaart van Nederland met de steden waar we het meest zoeken')
    return f'<svg class="nlmap" viewBox="-20 0 520 556" role="group" aria-label="{lab}"><g class="land">{PROV}</g>{pins}</svg>'

HERO = PHOTOS['hero'][0]
GPIC = {'documents': 'papers', 'from-abroad': 'packing', 'agent-fees': 'office', 'lease-types': 'sign', 'rental-contract': 'contract', 'deposit': 'empty', 'rental-scams': 'keys2', 'first-week': 'boxes'}
def gcard(k, l):
    i = 0 if l == 'en' else 1; g = GUIDES[k]
    return f'<a href="{url(k, l)}">{pic(GPIC[k], l, 1.5, "(min-width:900px) 25vw, 100vw")}<h3>{g[0][i]}</h3><p>{g[1][i]}</p></a>'
def STEPS(t):
    return [(t('Tell us what you need', 'Vertel wat je zoekt'), t('Fill in the form in a minute, or simply tell us in your own words.', 'Vul het formulier in één minuut in, of vertel het gewoon in je eigen woorden.'), [t('Where you want to live and from when', 'Waar je wilt wonen en vanaf wanneer'), t('What you can spend each month', 'Wat je per maand kunt uitgeven'), t('What you cannot do without', 'Wat je echt niet wilt missen')]),
            (t('We call and agree it in writing', 'We bellen en leggen het vast'), t('You get one contact person. Together you turn your wishes into a realistic search.', 'Je krijgt één contactpersoon. Samen maken jullie van je wensen een haalbare zoektocht.'), [t('A clear mandate, in English or Dutch', 'Een duidelijke opdracht, in het Nederlands of Engels'), t('A check of the documents you will need', 'Een check van de documenten die je nodig hebt'), t('We start once you have signed', 'We beginnen zodra je hebt getekend')]),
            (t('We search and plan the viewings', 'We zoeken en plannen bezichtigingen'), t('You only see homes that fit. We do the calling, the emails and the appointments.', 'Je ziet alleen woningen die passen. Wij doen het bellen, mailen en afspreken.'), [t('Viewing in person or by video', 'Bezichtigen ter plekke of via video'), t('We check who is renting it out', 'We controleren wie er verhuurt'), t('You always know where your search stands', 'Je weet altijd hoe je zoektocht ervoor staat')]),
            (t('You sign and get the keys', 'Jij tekent en krijgt de sleutels'), t('We go through the lease with you, line by line if you like. You decide.', 'We nemen het huurcontract met je door, desnoods regel voor regel. Jij beslist.'), [t('Unusual clauses explained in plain language', 'Vreemde bepalingen uitgelegd in gewone taal'), t('Deposit and costs checked against the rules', 'Borg en kosten getoetst aan de regels'), t('You pay us when you have the keys', 'Je betaalt ons als je de sleutels hebt')])]
def parts(l):
    t = P(l); R = '#register'
    checks = [(t('Who owns the home', 'Wie de eigenaar is'), t('We check that the person offering the home owns it or may rent it out. Ownership is recorded in the public land registry.', 'We controleren of de aanbieder de eigenaar is of de woning mag verhuren. Eigendom staat in het openbare Kadaster.'), 'https://www.kadaster.nl/', 'Kadaster'),
              (t('Where your money goes', 'Waar je geld naartoe gaat'), t('The name on the bank account should match the landlord. If it does not, you hear it from us before any money moves.', 'De naam bij de rekening hoort bij de verhuurder te passen. Klopt dat niet, dan hoor je het van ons voordat er geld verhuist.'), 'https://www.fraudehelpdesk.nl/campagnes/een-dak-boven-je-hoofd-of-van-je-centen-beroofd/', 'Fraudehelpdesk'),
              (t('Whether the rent is allowed', 'Of de huur mag'), t('We compare the rent with the legal limits and the quality of the home. If it is too high, we tell you.', 'We leggen de huur naast de wettelijke grenzen en de kwaliteit van de woning. Is die te hoog, dan zeggen we dat.'), 'https://www.rijksoverheid.nl/onderwerpen/huurwoning-zoeken/vraag-en-antwoord/wat-is-het-verschil-tussen-een-sociale-huurwoning-een-middenhuurwoning-en-een-huurwoning-in-de-vrije-sector', 'Rijksoverheid'),
              (t('What the deposit is', 'Hoe hoog de borg is'), t('At most two months’ basic rent for leases signed since 1 July 2023, returned within 14 days, or 30 days if costs are deducted.', 'Maximaal twee maanden kale huur bij contracten sinds 1 juli 2023. Je krijgt die binnen 14 dagen terug, of binnen 30 dagen als er kosten af gaan.'), 'https://www.rijksoverheid.nl/vraag-en-antwoord/woning-huren/woning-huren-waarborgsom', 'Rijksoverheid'),
              (t('What the lease really says', 'Wat het contract echt zegt'), t('We read it with you and explain unusual or one-sided clauses in plain language.', 'We lezen het met je door en leggen ongebruikelijke of eenzijdige bepalingen in gewone taal uit.'), 'https://www.volkshuisvestingnederland.nl/onderwerpen/huren-en-wonen/wet-goed-verhuurderschap/voor-huurders', 'Volkshuisvesting Nederland')]
    faq = [(t('What does Property Direct do?', 'Wat doet Property Direct?'), t('We are a property agency in the Netherlands. We find rental homes for tenants, and help people buy, sell or let a home. You have one contact person from start to finish.', 'Wij zijn een vastgoedkantoor in Nederland. We zoeken huurwoningen voor huurders en helpen mensen bij het kopen, verkopen of verhuren van een woning. Je hebt van begin tot eind één contactpersoon.')),
           (t('What does it cost to find a rental home?', 'Wat kost het om een huurwoning te laten zoeken?'), t('Our fee is 1.5 times your total monthly rent, plus 21% VAT. If you sign our mandate by 31 January 2027, it is 1 time your total monthly rent, plus 21% VAT. If we do not find your home, you pay nothing.', 'Ons tarief is 1,5 keer je totale maandhuur, plus 21% btw. Teken je onze opdracht uiterlijk 31 januari 2027, dan is het 1 keer je totale maandhuur, plus 21% btw. Vinden we geen woning, dan betaal je niets.')),
           (t('When do I pay?', 'Wanneer betaal ik?'), t('When you collect the keys on your first day. Nothing when you register, nothing for the mandate and nothing while we search.', 'Als je op je eerste dag de sleutels ophaalt. Niets bij je aanmelding, niets voor de opdracht en niets terwijl we zoeken.')),
           (t('Do landlords pay you too?', 'Betalen verhuurders jullie ook?'), t('No. For each home we work for one side. If we search for you, the landlord pays us nothing. If we let a home for an owner, the tenant never pays us a fee.', 'Nee. Per woning werken we voor één kant. Zoeken we voor jou, dan betaalt de verhuurder ons niets. Verhuren we een woning voor een eigenaar, dan betaalt de huurder ons nooit een vergoeding.')),
           (t('How long does it take?', 'Hoelang duurt het?'), t('That depends on the city, your budget and how flexible you are, so we do not promise a date. You always know where your search stands.', 'Dat hangt af van de stad, je budget en hoe flexibel je bent. We beloven daarom geen datum. Je weet wel altijd hoe je zoektocht ervoor staat.')),
           (t('Can I search from abroad?', 'Kan ik vanuit het buitenland zoeken?'), t('Yes. Everything up to the keys can be arranged remotely, and we work in English and Dutch.', 'Ja. Alles tot aan de sleutel kan op afstand, en we werken in het Nederlands en Engels.')),
           (t('What is the mandate?', 'Wat is de opdracht?'), t('The written agreement in which you ask us to search for you. We start once you have signed it. Registering on this website is not a mandate.', 'De schriftelijke afspraak waarin je ons vraagt om voor je te zoeken. We beginnen als je die hebt getekend. Aanmelden op deze website is nog geen opdracht.')),
           (t('Can I cancel?', 'Kan ik annuleren?'), t('Yes, at any time before you sign a lease, free of charge. As a consumer you also have a 14-day right of withdrawal.', 'Ja, op elk moment voordat je een huurcontract tekent, en zonder kosten. Als consument heb je ook 14 dagen bedenktijd.'))]
    svc = {"@type": "Service", "@id": SITE + "/#rental-search", "name": t('Rental home search', 'Huurwoning zoeken'), "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"},
           "offers": [{"@type": "Offer", "description": t('1.5 times the total monthly rent plus 21% VAT, payable only on success', '1,5 keer de totale maandhuur plus 21% btw, alleen bij succes')}, {"@type": "Offer", "description": t('New Year offer: 1 time the total monthly rent plus 21% VAT', 'Nieuwjaarsactie: 1 keer de totale maandhuur plus 21% btw'), "validThrough": "2027-01-31"}]}
    steps = STEPS(t)
    row = ''.join(f'<li><a href="{url("city-" + c["slug"], l)}" data-city="{c["slug"]}" data-lead="{e(c["lead"][t.i])}">{c[l]}</a></li>' for c in CITIES)
    vs = [(t('Finding homes', 'Woningen vinden'), t('Checking every site yourself, several times a day', 'Zelf alle sites bijhouden, meerdere keren per dag'), t('We follow the market for you, also through our own network', 'Wij houden het aanbod voor je bij, ook via ons eigen netwerk')),
          (t('Responding', 'Reageren'), t('One of many messages, often without a reply', 'Eén van de vele berichten, vaak zonder antwoord'), t('We call and introduce you with a complete profile', 'Wij bellen en stellen je voor met een compleet profiel')),
          (t('Viewing', 'Bezichtigen'), t('Taking time off, or not being able to come at all', 'Vrij nemen, of helemaal niet kunnen komen'), t('We plan the appointments, by video too', 'Wij plannen de afspraken, ook via video')),
          (t('Risk of a scam', 'Kans op oplichting'), t('Working out for yourself who you are dealing with', 'Zelf uitzoeken met wie je te maken hebt'), t('We check the owner and the payment details', 'Wij controleren de eigenaar en de betaalgegevens')),
          (t('The lease', 'Het contract'), t('Pages of Dutch legal text', 'Pagina’s juridische taal'), t('Explained in plain English or Dutch before you sign', 'Uitgelegd in gewone taal voordat je tekent')),
          (t('Costs', 'Kosten'), t('Your own time, with no certainty', 'Je eigen tijd, zonder zekerheid'), t('Only a fee if we find your home', 'Alleen een tarief als we je woning vinden'))]
    return t, checks, faq, svc, steps, row, vs

def home(l):
    t, checks, faq, svc, steps, row, vs = parts(l); R = '#register'
    cats = [('rentp', 'living', t('Rent', 'Huren'), t('I am looking for a rental home', 'Ik zoek een huurwoning')), ('buy', 'interior', t('Buy', 'Kopen'), t('I want to buy a home', 'Ik wil een woning kopen')), ('sell', 'keys2', t('Sell', 'Verkopen'), t('I want to sell my home', 'Ik wil mijn woning verkopen')), ('let', 'viewing', t('Let', 'Verhuren'), t('I want to let my property', 'Ik wil mijn woning verhuren'))]
    shots = ['kitchen', 'sign', 'empty', 'keys']
    words = t('rental home|new home|buyer|tenant', 'huurwoning|koopwoning|koper|huurder')
    ring = lambda dup: ''.join(f'<a href="{url("city-" + c["slug"], l)}"{" tabindex=-1" if dup else ""}>{pic("c-" + c["slug"], l, 0.8, "(min-width:900px) 320px, 60vw", alt="", widths=(480, 800))}<span>{c[l]}</span></a>' for c in CITIES)
    body = f'''<section class="hero">
<div class="hero-media" id="film" data-wide="/film/wide.mp4?v={V}" data-tall="/film/tall.mp4?v={V}">{pic('hero', l, 1.6, '100vw', lazy=False)}</div><div class="wrap hero-in"><h1>{t('We find your', 'Wij vinden je')} <span class="rot" data-words="{words}"><b class="on">{words.split('|')[0]}</b></span></h1>
<div class="hero-b"><p>{t('Property Direct is your property agency for renting, buying, selling and letting, anywhere in the Netherlands.', 'Property Direct is jouw vastgoedkantoor voor huren, kopen, verkopen en verhuren, in heel Nederland.')}</p>
<form class="finder" id="finder" action="{R}"><p class="sent">{t("I’m looking for", 'Ik zoek')} <label><span class="sr">{t('Type of home', 'Soort woning')}</span><select name="op_zoek_naar"><option value="">{t('a home', 'een woning')}</option><option value="Kamer">{t('a room', 'een kamer')}</option><option value="Studio">{t('a studio', 'een studio')}</option><option value="Appartement">{t('an apartment', 'een appartement')}</option><option value="Huis">{t('a house', 'een huis')}</option></select></label> in <label><span class="sr">{t('City', 'Stad')}</span><select name="regio"><option value="{t('Anywhere in the Netherlands', 'Heel Nederland')}">{t('any Dutch city', 'heel Nederland')}</option>{''.join(f'<option>{c[l]}</option>' for c in CITIES)}<option value="">{t('another place', 'een andere plaats')}</option></select></label>.</p>
<button class="btn" type="submit">{t('Find my home', 'Vind mijn woning')}</button></form></div></div><button class="pause" type="button" id="film-b" hidden data-on="{t('Pause', 'Pauzeer')}" data-off="{t('Play', 'Speel af')}">{t('Pause', 'Pauzeer')}</button></section>

{figures(l)}

<section class="cats"><h2 class="sr">{t('What can we do for you?', 'Waarmee kunnen we je helpen?')}</h2>{''.join(f'<a href="{url(k, l)}">{pic(ph, l, 0.8, "(min-width:900px) 40vw, 50vw")}<div><h3>{n}</h3><p>{d}</p></div></a>' for k, ph, n, d in cats)}</section>

<section class="sec how4" id="how"><div class="wrap"><h2>{t('In four steps to your keys', 'In vier stappen naar je sleutel')}</h2><ol>{''.join(f'<li><div class="im">{pic(shots[i], l, 0.8, "(min-width:900px) 24vw, 70vw")}</div><h3>{h}</h3><p>{p}</p></li>' for i, (h, p, xs) in enumerate(steps))}</ol></div></section>

<section class="sec fee" id="fee"><div class="wrap"><h2>{t('Fair prices, clear agreements', 'Eerlijke prijzen, duidelijke afspraken')}</h2>
<p class="giant"><span class="on-promo">{t('1 month’s rent', '1 maand huur')}</span><span class="off-promo">{t('1.5 months’ rent', '1,5 maand huur')}</span></p>
<div class="fee-b"><p class="big">{t('Our fee for finding your rental home', 'Ons tarief voor het vinden van je huurwoning')}<span class="on-promo">{t(', instead of 1.5, for mandates signed by 31 January 2027', ', in plaats van 1,5, voor opdrachten getekend t/m 31 januari 2027')}</span>. {t('Plus 21% VAT. No home, no fee.', 'Plus 21% btw. Geen woning, geen kosten.')}</p><a class="link" href="{url('rentp', l)}#terms">{t('See exactly how it works', 'Bekijk precies hoe het werkt')}</a></div></div></section>

<section class="ring-s" id="cities"><div class="wrap ring-h"><h2>{t('From Groningen to Maastricht', 'Van Groningen tot Maastricht')}</h2><a class="link" href="{url('cities', l)}">{t('All cities', 'Alle steden')}</a></div>
<div class="ring"><div>{ring(0)}</div><div aria-hidden="true">{ring(1)}</div></div></section>

<section class="sec reg" id="register"><div class="wrap split-l"><div class="stick"><h2>{t('Tell us about your next home', 'Vertel ons over je volgende woning')}</h2><p class="big">{t('Two short steps, free and without obligation. You hear from us within one working day.', 'Twee korte stappen, gratis en vrijblijvend. Je hoort binnen één werkdag van ons.')}</p>{person(l)}</div>{rent_form(l)}</div></section>

<section class="sec prac"><div class="wrap"><h2>{t('Arranged quickly', 'Snel geregeld')}</h2>{plinks(l)}<a class="link" href="{url('links', l)}">{t('All practical information', 'Alle praktische informatie')}</a></div></section>

<section class="sec soft" id="faq"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2><a class="link" href="{url('guides', l)}">{t('Read our guides', 'Lees onze gidsen')}</a></div>{faq_html(faq[:5])}</div></section>'''
    page('home', l, t('Property Direct | Rental and property agency in the Netherlands', 'Property Direct | Aanhuurmakelaar en vastgoedadvies in Nederland'),
         t('We find your room, studio, apartment or house anywhere in the Netherlands, from Groningen to Maastricht. No cure, no pay. Also for buying and selling.', 'Wij vinden je kamer, studio, appartement of huis in heel Nederland, van Groningen tot Maastricht. No cure, no pay. Ook voor kopen en verkopen.'),
         body, [svc, faq_ld(faq[:5])], True, preload=f'<link rel="preload" as="image" type="image/webp" imagesrcset="{", ".join(f"/img/{HERO}-{w}x{round(w / 1.6)}.webp {w}w" for w in (480, 800, 1200, 1800, 2400))}" imagesizes="100vw" fetchpriority="high">' + chr(10))


def rentp(l):
    t, checks, faq, svc, steps, row, vs = parts(l)
    body = sub_hero(t('We find your rental home', 'Wij vinden je huurwoning'), t('A room, studio, apartment or house, anywhere in the Netherlands. We search, plan the viewings and check the lease.', 'Een kamer, studio, appartement of huis, in heel Nederland. Wij zoeken, plannen de bezichtigingen en controleren het contract.'), 'living', l, ('#register', t('Find my home', 'Vind mijn woning'))) + f'''
<section class="sec versus"><div class="wrap"><h2>{t('Searching alone, or with us', 'Zelf zoeken, of samen met ons')}</h2><table class="vs"><thead><tr><td></td><th scope="col">{t('On your own', 'Zelf zoeken')}</th><th scope="col">{t('With Property Direct', 'Met Property Direct')}</th></tr></thead><tbody>{''.join(f'<tr><th scope="row">{a}</th><td data-l="{t("On your own", "Zelf zoeken")}">{b}</td><td data-l="{t("With Property Direct", "Met Property Direct")}">{c}</td></tr>' for a, b, c in vs)}</tbody></table></div></section>
<section class="sec fee" id="terms"><div class="wrap"><h2>{t('What you can count on', 'Waar je op kunt rekenen')}</h2><dl class="terms"><div><dt>{t('Nothing upfront', 'Niets vooraf')}</dt><dd>{t('Registering is free. You pay when you collect the keys.', 'Inschrijven is gratis. Je betaalt als je de sleutels ophaalt.')}</dd></div><div><dt>{t('No home, no fee', 'Geen woning, geen kosten')}</dt><dd>{t('If we do not find your home, you pay nothing.', 'Vinden we geen woning, dan betaal je niets.')}</dd></div><div><dt>{t('Only on your side', 'Alleen aan jouw kant')}</dt><dd>{t('The landlord pays us nothing, so we work for you alone.', 'De verhuurder betaalt ons niets, dus we werken alleen voor jou.')}</dd></div><div><dt>{t('Time to think', 'Tijd om na te denken')}</dt><dd>{t('You have a 14-day right of withdrawal, and can stop at any time before you sign a lease.', 'Je hebt 14 dagen bedenktijd en kunt altijd stoppen voordat je een huurcontract tekent.')}</dd></div></dl></div></section>
<section class="sec shield soft" id="shield"><div class="wrap split-l"><div class="stick"><h2>{t('We check it before you sign', 'Wij controleren voordat jij tekent')}</h2><p class="big">{t('Rental scams are real, and a lease is a long document in a language that may not be yours. These are the five things we always look at.', 'Huurfraude bestaat echt, en een huurcontract is lang. Naar deze vijf dingen kijken we altijd.')}</p><a class="link" href="{url('rental-scams', l)}">{t('How to spot a rental scam', 'Zo herken je huurfraude')}</a></div>
<div class="checks">{''.join(f'<div><h3>{h}</h3><p>{p} <a href="{u}" target="_blank" rel="noopener">{t("Source", "Bron")}: {n}</a></p></div>' for h, p, u, n in checks)}</div></div></section>
<section class="sec reg" id="register"><div class="wrap split-l"><div class="stick"><h2>{t('Tell us about your next home', 'Vertel ons over je volgende woning')}</h2><p class="big">{t('Two short steps, free and without obligation. You hear from us within one working day.', 'Twee korte stappen, gratis en vrijblijvend. Je hoort binnen één werkdag van ons.')}</p>{person(l)}</div>{rent_form(l)}</div></section>
<section class="sec whos"><div class="wrap"><h2>{t('For every new start', 'Voor elke nieuwe start')}</h2><div class="cards3">{''.join(f'<a href="{url(k, l)}">{pic(k, l, 1.25, "(min-width:900px) 32vw, 100vw")}<h3>{A["name"][t.i]}</h3><p>{A["card"][t.i]}</p><span>{t("Read more", "Lees meer")}</span></a>' for k, A in AUD.items())}</div></div></section>
<section class="sec soft" id="faq"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2></div>{faq_html(faq)}</div></section>'''
    page('rentp', l, t('Rental agent for tenants in the Netherlands | Property Direct', 'Aanhuurmakelaar: huurwoning laten zoeken | Property Direct'), t('Let us find your rental home. We search nationwide, plan viewings and check the lease. You only pay when you have the keys.', 'Laat je huurwoning zoeken. Wij zoeken in heel Nederland, plannen bezichtigingen en controleren het contract. Je betaalt pas bij de sleutels.'),
         body, [svc, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (t('Renting', 'Huren'), url('rentp', l))])])

PL = [('https://www.belastingdienst.nl/rekenhulpen/toeslagen/', ('Rent benefit', 'Huurtoeslag'), ('Make a trial calculation', 'Maak een proefberekening'), 'Belastingdienst'),
      ('https://www.rijksoverheid.nl/vraag-en-antwoord/gemeenten/hoe-kan-ik-mijn-verhuizing-doorgeven-aan-de-gemeente', ('Registering', 'Inschrijven'), ('Report your new address', 'Geef je nieuwe adres door'), 'Rijksoverheid'),
      ('https://www.huurcommissie.nl/support/rent-check', ('Rent check', 'Huurprijscheck'), ('Check whether your rent is right', 'Controleer of je huur klopt'), 'Huurcommissie'),
      ('https://www.rijksoverheid.nl/onderwerpen/woning-huren/stappenplan-woning-huren', ('Your rights', 'Je rechten'), ('Renting step by step', 'Huren, stap voor stap'), 'Rijksoverheid')]
def plinks(l):
    i = 0 if l == 'en' else 1
    return '<ul class="pl">' + ''.join(f'<li><a href="{u}" target="_blank" rel="noopener"><small>{o}</small><h3>{h[i]}</h3><p>{d[i]}</p><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M10 30L30 10M13 10h17v17"/></svg></a></li>' for u, h, d, o in PL) + '</ul>'
def links(l):
    t = P(l)
    qa = [(t('Can I get rent benefit?', 'Kan ik huurtoeslag krijgen?'), t('That depends on your income, savings, rent, age and household. Your home usually needs its own lockable front door, kitchen, toilet and shower or bath. A room in a shared house therefore rarely qualifies. The trial calculation of the Dutch tax authorities shows where you stand.', 'Dat hangt af van je inkomen, vermogen, huur, leeftijd en huishouden. Je woning heeft meestal een eigen voordeur die op slot kan, een keuken, een toilet en een douche of bad nodig. Een kamer in een gedeeld huis komt daarom zelden in aanmerking. De proefberekening van de Belastingdienst laat zien waar je staat.')),
          (t('When do I register with the municipality?', 'Wanneer schrijf ik me in bij de gemeente?'), t('Report a move at most five days after it, and no more than four weeks before. You need a valid ID and proof of residence, such as your lease. If you come from abroad for more than four months, you register within five days of arrival.', 'Geef je verhuizing uiterlijk vijf dagen erna door, en op zijn vroegst vier weken ervoor. Je hebt een geldig identiteitsbewijs en een bewijs van bewoning nodig, zoals je huurcontract. Kom je voor langer dan vier maanden uit het buitenland, dan schrijf je je binnen vijf dagen na aankomst in.')),
          (t('How much income do I need?', 'Hoeveel inkomen heb ik nodig?'), t('There is no legal rule for the private sector. Each landlord sets a requirement, usually a multiple of the monthly rent. If your income is too low, a guarantor can sometimes help. We ask before you view.', 'Voor de vrije sector is er geen wettelijke regel. Elke verhuurder stelt een eigen eis, meestal een aantal keer de maandhuur. Is je inkomen te laag, dan kan een garantsteller soms helpen. Wij vragen het na voordat je gaat kijken.')),
          (t('Is my rent too high?', 'Betaal ik te veel huur?'), t('With the rent check of the Huurcommissie you count the points of your home and see the maximum rent. There is one version for self-contained homes and one for rooms.', 'Met de huurprijscheck van de Huurcommissie tel je de punten van je woning en zie je de maximale huur. Er is een versie voor zelfstandige woningen en een voor kamers.')),
          (t('Who helps me with a dispute?', 'Wie helpt me bij een conflict?'), t('Start with your landlord, in writing. After that you can turn to the Huurcommissie, the reporting point of your municipality or the free legal help of the Juridisch Loket.', 'Begin schriftelijk bij je verhuurder. Daarna kun je terecht bij de Huurcommissie, het meldpunt van je gemeente of het gratis Juridisch Loket.'))]
    body = sub_hero(t('Practical information for tenants', 'Praktische informatie voor huurders'), t('Short answers to the questions we hear every day, with direct links to the official bodies.', 'Korte antwoorden op de vragen die we elke dag krijgen, met directe links naar de officiële instanties.')) + f'''
<section class="sec tight prac"><div class="wrap">{plinks(l)}</div></section>
<section class="sec soft"><div class="wrap split-l"><div class="stick"><h2>{t('Frequently asked', 'Vaak gevraagd')}</h2><a class="link" href="{url('guides', l)}">{t('Read our guides', 'Lees onze gidsen')}</a></div>{faq_html(qa)}</div></section>'''
    page('links', l, t('Rent benefit, registration and rent check | Property Direct', 'Huurtoeslag, inschrijven en huurprijscheck | Property Direct'), t('Short answers about rent benefit, registering, income requirements and the rent check, with links to the official Dutch bodies.', 'Korte antwoorden over huurtoeslag, inschrijven bij de gemeente, inkomenseisen en de huurprijscheck, met links naar de officiële instanties.'),
         body, [faq_ld(qa), crumbs(l, [('Property Direct', url('home', l)), (t('Practical', 'Praktisch'), url('links', l))])])

def service(k, l):
    t = P(l); i = t.i; A = SVC[k]; faq = [(q[i], a[i]) for q, a in A['faq']]
    body = sub_hero(A['h'][i], A['p'][i], A['photo'], l, ('#request', A['cta'][i])) + f'''
<section class="sec"><div class="wrap"><h2>{t('What we do for you', 'Wat we voor je doen')}</h2><div class="areas">{''.join(f'<div><h3>{h[i]}</h3><p>{p[i]}</p></div>' for h, p in A['points'])}</div></div></section>
<section class="sec reg" id="request"><div class="wrap split-l"><div class="stick"><h2>{A['cta'][i]}</h2><p class="big">{t('Two short steps. We contact you within one working day, and the first conversation is free.', 'Twee korte stappen. We nemen binnen één werkdag contact op en het eerste gesprek is gratis.')}</p>{person(l)}</div>{svc_form(k, l)}</div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2></div>{faq_html(faq)}</div></section>'''
    page(k, l, A['title'][i], A['desc'][i], body, [{"@type": "Service", "name": A['h'][i], "serviceType": A['name'][i], "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (A['name'][i], url(k, l))])])

from audiences import AUD
def audience(k, l):
    t = P(l); i = t.i; A = AUD[k]; n = A['name'][i]
    faq = [(q[i], a[i]) for q, a in A['faq']]
    row = ''.join(f'<li><a href="{url("city-" + c["slug"], l)}"><span>{c[l]}</span><small>{c["lead"][i]}</small></a></li>' for c in CITIES if c['slug'] in A['cities'])
    body = sub_hero(A['h'][i], A['p'][i], k, l) + f'''
<section class="sec"><div class="wrap"><h2>{A['points_h'][i]}</h2><div class="areas">{''.join(f'<div><h3>{h[i]}</h3><p>{p[i]}</p></div>' for h, p in A['points'])}</div></div></section>
<section class="sec soft"><div class="wrap split-l"><div class="stick"><h2>{A['cities_h'][i]}</h2><p class="big">{A['cities_p'][i]}</p></div><div><ul class="clist lead near">{row}</ul></div></div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Good to know', 'Goed om te weten')}</h2><a class="link" href="{url(A['guide'], l)}">{GUIDES[A['guide']][0][i]}</a></div>{faq_html(faq)}</div></section>
<section class="sec reg cta"><div class="wrap"><h2>{t('Shall we start looking?', 'Zullen we gaan zoeken?')}</h2><p class="big">{t('Tell us what you need. It takes a minute, costs nothing and you hear from us within one working day.', 'Vertel wat je zoekt. Het kost een minuut en verder niets. Je hoort binnen één werkdag van ons.')}</p><a class="btn" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>'''
    page(k, l, A['title'][i], A['desc'][i], body, [{"@type": "Service", "name": A['h'][i], "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "Netherlands"}, "audience": {"@type": "Audience", "audienceType": n}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (n, url(k, l))])])

def sub_hero(h, p, img=None, l='en', cta=None):
    if not img: return f'<section class="shero"><div class="wrap"><h1>{h}</h1><p class="big">{p}</p></div></section>'
    return f'<section class="shero has"><div class="wrap sh-g"><div><h1>{h}</h1><p class="big">{p}</p>{f'<a class="btn" href="{cta[0]}">{cta[1]}</a>' if cta else ''}</div>{pic(img, l, 1.15, "(min-width:900px) 48vw, 100vw", lazy=False)}</div></section>'


def cities(l):
    t = P(l)
    rows = ''.join(f'<a href="{url("city-" + c["slug"], l)}">{pic("c-" + c["slug"], l, 1.5, "(min-width:900px) 32vw, 100vw") if "c-" + c["slug"] in PHOTOS else ""}<h3>{c[l]}</h3><p>{c["lead"][t.i]}</p></a>' for c in sorted(CITIES, key=lambda c: "c-" + c["slug"] not in PHOTOS))
    body = sub_hero(t('Renting in the Netherlands, city by city', 'Huren in Nederland, stad voor stad'), t('What it is like to live there, which neighbourhoods suit you and where to look when your first choice is full.', 'Hoe het is om er te wonen, welke buurten bij je passen en waar je kijkt als je eerste keus vol zit.')) + f'''
<section class="sec cities tight mt"><div class="wrap split-l"><div class="stick"><p class="big" id="city-lead" data-base="{t('Pick a city on the map.', 'Kies een stad op de kaart.')}">{t('Pick a city on the map.', 'Kies een stad op de kaart.')}</p></div>{nlmap(l)}</div></section>
<section class="sec"><div class="wrap"><div class="cards3">{rows}</div></div></section>
<section class="sec reg cta"><div class="wrap"><h2>{t('Is your city not listed?', 'Staat jouw stad er niet bij?')}</h2><p class="big">{t('We search in the whole country. Tell us where you want to live.', 'We zoeken in het hele land. Vertel ons waar je wilt wonen.')}</p><a class="btn" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>'''
    page('cities', l, t('Renting in the Netherlands, city by city | Property Direct', 'Huurwoning per stad in Nederland | Property Direct'),
         t('Find a rental home in any Dutch city, from Groningen to Maastricht. Neighbourhoods, tips and personal help from Property Direct.', 'Een huurwoning vinden in elke Nederlandse stad, van Groningen tot Maastricht. Met buurten, tips en persoonlijke hulp van Property Direct.'),
         body, [crumbs(l, [('Property Direct', url('home', l)), (t('Cities', 'Steden'), url('cities', l))]), {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c[l], "url": SITE + url('city-' + c['slug'], l)} for i, c in enumerate(CITIES)]}])

def city(c, l):
    t = P(l); n = c[l]; i = t.i
    prov = {'groningen': ('Groningen',) * 2, 'leeuwarden': ('Friesland',) * 2, 'zwolle': ('Overijssel',) * 2, 'enschede': ('Overijssel',) * 2, 'haarlem': ('North Holland', 'Noord-Holland'), 'amsterdam': ('North Holland', 'Noord-Holland'), 'leiden': ('South Holland', 'Zuid-Holland'), 'the-hague': ('South Holland', 'Zuid-Holland'), 'delft': ('South Holland', 'Zuid-Holland'), 'rotterdam': ('South Holland', 'Zuid-Holland'), 'utrecht': ('Utrecht',) * 2, 'arnhem': ('Gelderland',) * 2, 'nijmegen': ('Gelderland',) * 2, 'maastricht': ('Limburg',) * 2}.get(c['slug'], ('North Brabant', 'Noord-Brabant'))[i]
    near = sorted([x for x in CITIES if x is not c], key=lambda x: (x['lat'] - c['lat']) ** 2 * 2.6 + (x['lon'] - c['lon']) ** 2)[:3]
    faq = [(t(f'How do I find a fair price in {n}?', f'Hoe vind ik een eerlijke prijs in {n}?'), t(f'We stand for good and honest prices. We compare the rent of every home in {n} with the legal limits and the quality of the home, and tell you if it is too high.', f'Wij staan voor goede en eerlijke prijzen. We leggen de huur van elke woning in {n} naast de wettelijke grenzen en de kwaliteit, en zeggen het als die te hoog is.')),
           (t(f'Who can help me find a rental home in {n}?', f'Wie helpt me een huurwoning te vinden in {n}?'), t(f'Property Direct searches in {n} on behalf of the tenant. We propose homes, plan the viewings and check the lease with you. If we do not find your home, you pay nothing.', f'Property Direct zoekt in {n} namens de huurder. We stellen woningen voor, plannen de bezichtigingen en controleren samen met jou het huurcontract. Vinden we geen woning, dan betaal je niets.')),
           (t(f'What does a rental agent in {n} cost?', f'Wat kost een aanhuurmakelaar in {n}?'), t(f'With us, 1.5 times your total monthly rent plus 21% VAT, payable when you collect the keys. For mandates signed by 31 January 2027 it is 1 time the monthly rent plus VAT.', f'Bij ons 1,5 keer je totale maandhuur plus 21% btw, te betalen als je de sleutels ophaalt. Voor opdrachten die uiterlijk 31 januari 2027 zijn getekend, is het 1 keer de maandhuur plus btw.')),
           (t(f'Where can I look if {n} is too full?', f'Waar kan ik kijken als er in {n} weinig vrij is?'), c['tip'][i]),
           (t(f'Can I find a home in {n} while I am still abroad?', f'Kan ik een woning in {n} vinden terwijl ik nog in het buitenland ben?'), t('Yes. We plan viewings by video, check who offers the home and go through the lease with you in English or Dutch.', 'Ja. We plannen bezichtigingen via video, controleren wie de woning aanbiedt en nemen het contract in het Nederlands of Engels met je door.'))]
    body = f'''<section class="shero cityh"><div class="wrap split-l"><div><nav class="crumb" aria-label="{t('Breadcrumb', 'Kruimelpad')}"><a href="{url('cities', l)}">{t('Cities', 'Steden')}</a></nav><h1>{t('Find a rental home in', 'Een huurwoning vinden in')} {n}</h1><p class="big">{c['lead'][i]}</p><a class="btn" href="{url('home', l)}?{'city' if l == 'en' else 'stad'}={n.replace(' ', '%20')}#register">{t('Search in', 'Zoeken in')} {n}</a></div>{pic('c-' + c['slug'], l, 1.25, '(min-width:900px) 55vw, 100vw', lazy=False) if 'c-' + c['slug'] in PHOTOS else nlmap(l, c['slug'])}</div></section>
<section class="brief"><div class="wrap"><dl><div><dt>{t('Province', 'Provincie')}</dt><dd>{prov}</dd></div><div><dt>{t('We search for', 'Wij zoeken')}</dt><dd>{t('Rooms, studios, apartments and houses', 'Kamers, studio’s, appartementen en huizen')}</dd></div><div><dt>{t('Neighbourhoods', 'Buurten')}</dt><dd>{', '.join(a[0] for a in c['areas'][:3])}</dd></div><div><dt>{t('You pay', 'Je betaalt')}</dt><dd>{t('Only once you have the keys', 'Pas als je de sleutels hebt')}</dd></div></dl></div></section>
<section class="sec"><div class="wrap split"><h2>{t('Living in', 'Wonen in')} {n}</h2><div><p class="big">{c['about'][i]}</p><p>{t('Who looks for a home here:', 'Wie zoekt hier een woning:')} {c['who'][i][0].lower()}{c['who'][i][1:]}</p></div></div></section>
<section class="sec soft"><div class="wrap"><h2>{t('Neighbourhoods to know', 'Buurten om te kennen')}</h2><div class="areas">{''.join(f'<div><h3>{a[0]}</h3><p>{a[1 + i]}</p></div>' for a in c['areas'])}</div><p class="tip"><strong>{t('Our tip.', 'Onze tip.')}</strong> {c['tip'][i]}</p></div></section>
<section class="sec"><div class="wrap"><h2>{t('How we find your home in', 'Zo vinden we je woning in')} {n}</h2><ol class="steps">{''.join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h, p, _ in STEPS(t))}</ol></div></section>
<section class="sec soft"><div class="wrap split-l"><div class="stick"><h2>{t('Questions about renting in', 'Vragen over huren in')} {n}</h2><a class="link" href="{url('rental-contract', l)}">{t('How to read a Dutch lease', 'Zo lees je een huurcontract')}</a></div>{faq_html(faq)}</div></section>
<section class="sec cities"><div class="wrap split-l"><div><h2>{t('Cities nearby', 'Steden in de buurt')}</h2><ul class="clist lead near">{''.join(f'<li><a href="{url("city-" + x["slug"], l)}"><span>{x[l]}</span><small>{x["lead"][i]}</small></a></li>' for x in near)}</ul></div>{nlmap(l, c['slug'])}</div></section>'''
    page('city-' + c['slug'], l, t(f'Rent in {n}: apartment, studio or room | Property Direct', f'Huurwoning {n}: appartement, studio of kamer | Property Direct'),
         t(f'Looking for a room, studio or apartment in {n}? We search for you, plan viewings and check your lease. Fair prices, no cure, no pay.', f'Een kamer, studio of appartement zoeken in {n}? Wij zoeken voor je, plannen bezichtigingen en controleren je contract. Eerlijke prijzen, no cure, no pay.'),
         body, [{"@type": "Service", "name": t(f'Rental home search in {n}', f'Huurwoning zoeken in {n}'), "serviceType": t('Tenant representation', 'Aanhuurbemiddeling'), "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "City", "name": n}}, faq_ld(faq), crumbs(l, [('Property Direct', url('home', l)), (t('Cities', 'Steden'), url('cities', l)), (n, url('city-' + c['slug'], l))])])

GUIDES = {'documents': (('Which documents do you need to rent a home?', 'Welke documenten heb je nodig om te huren?'), ('What a landlord may ask at each stage, and what you can keep to yourself.', 'Wat een verhuurder per stap mag vragen, en wat je voor jezelf mag houden.'), ('Which documents you need to rent a home in the Netherlands, when to share them, and what a landlord may not ask.', 'Welke documenten je nodig hebt om een woning te huren, wanneer je ze deelt en wat een verhuurder niet mag vragen.'), ('Documents for renting', 'Documenten om te huren'), ('Your name and contact details are enough at first. A payslip and employer’s statement follow once you are a serious candidate, and a protected copy of your ID only when the home is yours.', 'In het begin zijn je naam en contactgegevens genoeg. Een loonstrook en werkgeversverklaring geef je pas als je serieus in beeld bent, en een afgeschermde kopie van je ID pas als de woning voor jou is.')),
          'from-abroad': (('Renting in the Netherlands from abroad', 'Een huurwoning vinden vanuit het buitenland'), ('How to find a home before you arrive, without taking risks.', 'Hoe je een woning vindt voordat je aankomt, zonder risico te nemen.'), ('How to rent a home in the Netherlands while you are still abroad: video viewings, checking the landlord and registering.', 'Zo huur je vanuit het buitenland een woning in Nederland: bezichtigen via video, de verhuurder controleren en inschrijven.'), ('Renting from abroad', 'Huren vanuit het buitenland'), ('Ask for a live video viewing, check the owner in the land registry, make sure you can register at the address and never pay before you have seen a lease.', 'Vraag om een live bezichtiging via video, controleer de eigenaar in het Kadaster, zorg dat je je er mag inschrijven en betaal nooit voordat je een contract hebt gezien.')),
          'agent-fees': (('What does a rental agent cost, and when do you pay?', 'Wat kost een aanhuurmakelaar, en wanneer betaal je?'), ('When an agent may charge a tenant, when not, and what we charge ourselves.', 'Wanneer een makelaar een huurder iets mag rekenen, wanneer niet, en wat wij zelf vragen.'), ('When a Dutch rental agent may charge you a fee, when not, how to reclaim it, and what Property Direct costs.', 'Wanneer je bemiddelingskosten betaalt, wanneer niet, hoe je ze terugvraagt en wat Property Direct kost.'), ('What an agent costs', 'Wat een makelaar kost'), ('You only pay an agent if you hired them yourself and they find a home outside their own listings. If the agent works for the landlord, you pay nothing.', 'Je betaalt een makelaar alleen als je hem zelf inschakelt en hij een woning vindt buiten zijn eigen aanbod. Werkt de makelaar voor de verhuurder, dan betaal je niets.')),
          'lease-types': (('Permanent or temporary lease: what applies to you?', 'Vast of tijdelijk huurcontract: wat geldt voor jou?'), ('When a temporary lease is still allowed, how it ends and how you give notice.', 'Wanneer een tijdelijk contract nog mag, hoe het eindigt en hoe je zelf opzegt.'), ('Since July 2024 a permanent lease is the norm in the Netherlands. Who can still rent temporarily, and how to give notice.', 'Sinds juli 2024 is een vast huurcontract de norm. Lees wie nog tijdelijk mag huren en hoe je de huur opzegt.'), ('Permanent or temporary', 'Vast of tijdelijk contract'), ('Since 1 July 2024 a permanent lease is the norm. Temporary leases are only allowed for certain groups, such as students from another municipality, and usually last two years at most.', 'Sinds 1 juli 2024 is een vast contract de norm. Tijdelijk huren mag alleen nog voor bepaalde groepen, zoals studenten uit een andere gemeente, en meestal voor maximaal twee jaar.')),
          'rental-contract': (('How to read a Dutch rental contract', 'Zo lees je een huurcontract'), ('What to look at before you sign, based on official information from the Dutch government.', 'Waar je op let voordat je tekent, op basis van officiële informatie van de overheid.'), ('What belongs in a Dutch lease: allowed costs, deposit rules and the 2026 rent segments.', 'Wat er in een huurcontract hoort: toegestane kosten, borgregels en de huursegmenten van 2026.'), ('Reading a Dutch lease', 'Een huurcontract lezen'), ('Everything must be in writing. Check the end date, the deposit, the service costs and which rent segment the home belongs to.', 'Alles moet op papier staan. Kijk naar de einddatum, de borg, de servicekosten en in welk huursegment de woning valt.')),
          'deposit': (('Rental deposit: how much, and when do you get it back?', 'Borg: hoeveel mag het zijn en wanneer krijg je die terug?'), ('The rules for your deposit, and how to avoid a dispute when you leave.', 'De regels voor je borg, en hoe je discussie voorkomt als je vertrekt.'), ('How high a rental deposit can be in the Netherlands, what a landlord may deduct and when you get it back.', 'Hoe hoog de borg voor een huurwoning mag zijn, wat een verhuurder mag inhouden en wanneer je het geld terugkrijgt.'), ('Your deposit', 'Je borg'), ('At most two months’ basic rent for leases signed since 1 July 2023. You get it back within 14 days, or within 30 days if costs are deducted.', 'Maximaal twee maanden kale huur bij contracten sinds 1 juli 2023. Je krijgt de borg binnen 14 dagen terug, of binnen 30 dagen als er kosten af gaan.')),
          'rental-scams': (('How to spot a rental scam', 'Zo herken je huurfraude'), ('Rental scams target people in a hurry, often newcomers. A few calm checks before you pay go a long way.', 'Huurfraude richt zich op mensen met haast, vaak nieuwkomers. Een paar rustige controles voordat je betaalt helpen enorm.'), ('Checks that help you spot a rental scam in the Netherlands, and the rules that protect you.', 'Controles waarmee je huurfraude herkent, en de huurregels die jou beschermen.'), ('Spotting a rental scam', 'Huurfraude herkennen'), ('Check who owns the home, never pay before you have seen a lease, and be careful when someone puts you under time pressure.', 'Controleer wie de eigenaar is, betaal nooit voordat je een contract hebt gezien en pas op als iemand haast maakt.')),
          'first-week': (('Your first week in your new home', 'Je eerste week in je nieuwe huis'), ('The things to arrange in the first days after signing, in a sensible order.', 'Wat je in de eerste dagen na het tekenen regelt, in een handige volgorde.'), ('Registration, BSN, DigiD, health insurance and energy: your first week in the Netherlands.', 'Inschrijven, BSN, DigiD, zorgverzekering en energie: je eerste week geregeld.'), ('Your first week', 'Je eerste week'), ('Register with the municipality first. That gives you a BSN, which you need for DigiD, health insurance and almost everything else.', 'Schrijf je eerst in bij de gemeente. Dan krijg je een BSN, en dat heb je nodig voor DigiD, je zorgverzekering en bijna al het andere.'))}
LEGAL = {'terms': ('Terms and conditions', 'Algemene voorwaarden'), 'privacy': ('Privacy policy', 'Privacybeleid'), 'mandate': ('Mandate and cancellation', 'Opdracht en annuleren')}
def doc(name, l):
    s = open(os.path.join(HERE, 'docs', f'{name}.{l}.html'), encoding='utf-8').read()
    for k in LEGAL: s = s.replace(f'href="{k}.html"', f'href="{url(k, l)}"')
    return s
def docs(l):
    t = P(l); i = t.i
    cards = ''.join(gcard(k, l) for k in GUIDES)
    page('guides', l, t('Guides to renting in the Netherlands | Property Direct', 'Gidsen over huren in Nederland | Property Direct'), t('Plain-language guides on rental scams, Dutch leases and your first week, checked against official sources.', 'Begrijpelijke gidsen over huurfraude, huurcontracten en je eerste week, getoetst aan officiële bronnen.'),
         sub_hero(t('Move with confidence', 'Goed voorbereid verhuizen'), t('Short guides, checked against official Dutch sources.', 'Korte gidsen, getoetst aan officiële Nederlandse bronnen.'), 'boxes', l) + f'<section class="sec tight"><div class="wrap"><div class="cards3 four">{cards}</div></div></section>',
         [crumbs(l, [('Property Direct', url('home', l)), (t('Guides', 'Gidsen'), url('guides', l))])])
    for k, g in GUIDES.items():
        raw = doc(k, l); heads = re.findall(r'<h2>(.*?)</h2>', raw); n = iter(range(99))
        raw = re.sub(r'<h2>', lambda m: f'<h2 id="s{next(n) + 1}">', raw)
        toc = ''.join(f'<li><a href="#s{x + 1}">{re.sub(r"^[0-9]+[.] ", "", h)}</a></li>' for x, h in enumerate(heads))
        ks = list(GUIDES); more = [ks[(ks.index(k) + d) % len(ks)] for d in (1, 2, 3)]
        page(k, l, f'{g[0][i]} | Property Direct', g[2][i], sub_hero(g[0][i], g[1][i], GPIC[k], l) + f'''<section class="docs"><div class="wrap split-l"><nav class="toc stick" aria-label="{t('On this page', 'Op deze pagina')}"><h2>{t('On this page', 'Op deze pagina')}</h2><ol>{toc}</ol></nav><article class="doc"><div class="tldr"><strong>{t('In short', 'In het kort')}</strong><p>{g[4][i]}</p></div>{raw}</article></div></section>
<section class="sec soft"><div class="wrap"><h2>{t('Read on', 'Lees verder')}</h2><div class="cards3">{''.join(gcard(m, l) for m in more)}</div></div></section>
<section class="sec cities cta"><div class="wrap"><h2>{t('Rather have someone do it with you?', 'Liever iemand die het met je doet?')}</h2><p class="big">{t('We search, check and stay with you until you have the keys.', 'Wij zoeken, controleren en blijven erbij tot je de sleutels hebt.')}</p><a class="btn inv" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>''',
             [{"@type": "Article", "headline": g[0][i], "description": g[2][i], "abstract": g[4][i], "datePublished": UPDATED, "mainEntityOfPage": SITE + url(k, l), "inLanguage": l, "dateModified": UPDATED, "author": {"@id": SITE + "/#organization"}, "publisher": {"@id": SITE + "/#organization"}, "image": photo_ld(GPIC[k])}, crumbs(l, [('Property Direct', url('home', l)), (t('Guides', 'Gidsen'), url('guides', l)), (g[0][i], url(k, l))])])
    for k, g in LEGAL.items():
        page(k, l, f'{g[i]} | Property Direct', t(f'{g[0]} of Property Direct, in plain language.', f'{g[1]} van Property Direct, in gewone taal.'), sub_hero(g[i], t('Last updated: 22 December 2026', 'Laatst bijgewerkt: 22 december 2026')) + f'<section class="docs"><div class="wrap"><article class="doc">{doc(k, l)}</article></div></section>')

def about(l):
    t = P(l)
    pr = [(t('We take one side', 'Wij kiezen één kant'), t('For each home we represent one side: the tenant or the landlord, the buyer or the seller. Never both. That way you always know whose interests come first.', 'Per woning staan we aan één kant: huurder of verhuurder, koper of verkoper. Nooit allebei. Zo weet je altijd wiens belang vooropstaat.')),
          (t('We say it as it is', 'Wij zeggen het eerlijk'), t('If a rent is too high, a clause is odd or a wish is not realistic, you hear it from us before you decide.', 'Is een huur te hoog, een bepaling vreemd of een wens niet haalbaar, dan hoor je dat voordat je beslist.')),
          (t('We only earn when it works', 'Wij verdienen pas als het lukt'), t('You pay nothing to register and nothing while we search. Our fee is due when you collect the keys.', 'Je betaalt niets bij je aanmelding en niets terwijl we zoeken. Ons tarief betaal je als je de sleutels ophaalt.')),
          (t('We keep it private', 'Wij houden het privé'), t('Your documents, your address and your story stay with us. That is also why you will not find client names on this website.', 'Je documenten, je adres en je verhaal blijven bij ons. Daarom vind je op deze website ook geen namen van klanten.'))]
    body = sub_hero(t('A property agency that sits next to you', 'Een vastgoedkantoor dat naast je zit'), t('Property Direct helps people rent, buy, sell and let homes throughout the Netherlands. Personal, honest and in plain language, in English and Dutch.', 'Property Direct helpt mensen bij het huren, kopen, verkopen en verhuren van woningen in heel Nederland. Persoonlijk, eerlijk en in gewone taal, in het Nederlands en Engels.'), 'talk', l) + f'''
<section class="sec state"><div class="wrap"><p>{t('We want to make the Dutch housing market a little fairer, by being open about what we do and treating people like people.', 'We willen de Nederlandse woningmarkt een stukje eerlijker maken, door open te zijn over wat we doen en mensen als mensen te behandelen.')}</p></div></section>
{figures(l)}
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('Who you talk to', 'Wie je spreekt')}</h2></div>{person(l)}</div></section>
<section class="sec soft"><div class="wrap"><h2>{t('What we stand for', 'Waar we voor staan')}</h2><div class="areas">{''.join(f'<div><h3>{h}</h3><p>{p}</p></div>' for h, p in pr)}</div></div></section>
<section class="sec"><div class="wrap split-l"><div class="stick"><h2>{t('The facts', 'De feiten')}</h2></div><dl class="facts"><div><dt>{t('What we do', 'Wat we doen')}</dt><dd>{t('Search for rental homes for tenants, and help people buy, sell or let', 'Huurwoningen zoeken voor huurders, en mensen helpen kopen, verkopen of verhuren')}</dd></div><div><dt>{t('Where', 'Waar')}</dt><dd>{t('The whole of the Netherlands', 'Heel Nederland')}</dd></div><div><dt>{t('Languages', 'Talen')}</dt><dd>{t('English and Dutch', 'Nederlands en Engels')}</dd></div><div><dt>{t('Response', 'Reactie')}</dt><dd>{t('Within one working day', 'Binnen één werkdag')}</dd></div><div><dt>{t('Company', 'Bedrijf')}</dt><dd>Property Direct vof, KvK {KVK}</dd></div></dl></div></section>
<section class="sec cities cta"><div class="wrap"><h2>{t('Shall we get to know each other?', 'Zullen we kennismaken?')}</h2><p class="big">{t('Tell us what you are looking for. It costs nothing and commits you to nothing.', 'Vertel ons wat je zoekt. Het kost niets en verplicht je tot niets.')}</p><a class="btn inv" href="{url('home', l)}#register">{t('Find my home', 'Vind mijn woning')}</a></div></section>'''
    page('about', l, t('About us | Property Direct, property agency in the Netherlands', 'Over ons | Property Direct, vastgoedkantoor in Nederland'), t('Property Direct helps people rent, buy, sell and let homes throughout the Netherlands. Read how we work and what we stand for.', 'Property Direct helpt mensen bij het huren, kopen, verkopen en verhuren van woningen in heel Nederland. Lees hoe we werken en waar we voor staan.'),
         body, [{"@type": "AboutPage", "url": SITE + url('about', l), "mainEntity": {"@id": SITE + "/#organization"}}, crumbs(l, [('Property Direct', url('home', l)), (t('About us', 'Over ons'), url('about', l))])])

for l in ('en', 'nl'):
    about(l)
    for k in AUD: audience(k, l)
    home(l); rentp(l); links(l); cities(l)
    for k in SVC: service(k, l)
    docs(l)
    for c in CITIES: city(c, l)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
for k, (en, nl) in URLS.items():
    for u in (en, nl): sm += f'<url><loc>{SITE}{u}</loc><lastmod>{UPDATED}</lastmod><xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/><xhtml:link rel="alternate" hreflang="nl" href="{SITE}{nl}"/></url>\n'
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm + '</urlset>\n')
LAB = {'home': 'Home', 'rentp': 'Finding a rental home', 'buy': 'Buying', 'sell': 'Selling', 'let': 'Letting, for landlords and managers', 'links': 'Practical information for tenants', 'cities': 'Renting per city', 'guides': 'Guides', 'about': 'About us', 'students': 'For students', 'professionals': 'For young professionals', 'expats': 'For expats', 'terms': 'Terms and conditions', 'privacy': 'Privacy policy', 'mandate': 'Mandate and cancellation'}
lt = '# Property Direct\n\n> Property agency in the Netherlands. Finds rental homes on behalf of tenants (no cure, no pay) and helps people buy, sell or let. Works in English and Dutch, nationwide. KvK ' + KVK + '.\n\n## Key facts\n- Rental search fee: 1.5 times the total monthly rent plus 21% VAT, payable when the tenant collects the keys. For mandates signed by 31 January 2027: 1 time the total monthly rent plus 21% VAT.\n- No registration fee. No home found means no fee. For each home it works for one side only; tenants never pay a fee for a home it lets on behalf of an owner.\n- Buying, selling and letting: personal proposal on request.\n- Works in the whole of the Netherlands, for rooms, studios, apartments and houses. Stands for good and honest prices.\n- More than 8 years of experience, over 5 million euros in rental contracts arranged, more than 30 partners.\n- Direct contact: Jalal, account manager, phone and WhatsApp ' + TELN + '.\n\n## Pages\n'
for k, (en, nl) in URLS.items(): lt += f'- [{LAB.get(k) or (next(c["en"] for c in CITIES if "city-" + c["slug"] == k) + ": renting" if k.startswith("city-") else GUIDES[k][0][0])}]({SITE}{en}) ([Nederlands]({SITE}{nl}))\n'
open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8').write(lt)
def plain(x): return re.sub(r'\n{3,}', '\n\n', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<li>', '- ', re.sub(r'<h2>(.*?)</h2>', r'\n### \1\n', re.sub(r'</(p|li|ul|ol)>', '\n', x)))))).strip()
full = lt.split('## Pages')[0] + '- Contact: the forms on https://propertydirect.nl/#register (renting), /buying, /selling and /landlords (letting).\n\n'
for k, g in GUIDES.items(): full += f'## {g[0][0]}\nSource: {SITE}{url(k, "en")}\n\nIn short: {g[4][0]}\n\n{plain(doc(k, "en"))}\n\n'
for c in CITIES: full += f'## Renting in {c["en"]}\nSource: {SITE}{url("city-" + c["slug"], "en")}\n\n{c["lead"][0]} {c["about"][0]}\n\n' + ''.join(f'- {a[0]}: {a[1]}\n' for a in c['areas']) + f'\nWho looks for a home here: {c["who"][0]}\nTip: {c["tip"][0]}\n\n'
open(os.path.join(ROOT, 'llms-full.txt'), 'w', encoding='utf-8').write(full)
ids = ', '.join(str(v[0]) for v in PHOTOS.values() if len(v) == 4)
open(os.path.join(ROOT, 'worker.js'), 'w').write('''// Generated by scripts/site/build.py. Serves our chosen stock photos from our own domain, resized and cached.
const IDS = new Set([''' + ids + ''']);
export default {
  async fetch(req, env) {
    const u = new URL(req.url), m = u.pathname.match(/^\\/img\\/(\\d+)-(\\d{2,4})x(\\d{2,4})\\.webp$/);
    if (!m) return env.ASSETS.fetch(req);
    const [, id, w, h] = m.map(Number);
    if ((req.method !== 'GET' && req.method !== 'HEAD') || !IDS.has(id) || w > 2400 || h > 2900) return new Response('Not found', { status: 404 });
    const src = `https://images.pexels.com/photos/${id}/pexels-photo-${id}.jpeg?auto=compress&cs=tinysrgb&fit=crop&w=${w}&h=${h}&fm=webp`;
    let r;
    for (let i = 0; i < 4; i++) {
      if (i) await new Promise((ok) => setTimeout(ok, 250 * i));
      // Only good answers are cached, so one failed resize never sticks.
      r = await fetch(src, { cf: { cacheEverything: true, cacheTtlByStatus: { '200-299': 31536000, '300-599': -1 } } }).catch(() => null);
      if (r && r.ok) break;
    }
    if (!r || !r.ok) return new Response('Photo unavailable: ' + (r ? r.status : 'network'), { status: 502, headers: { 'Cache-Control': 'no-store' } });
    return new Response(r.body, { headers: { 'Content-Type': r.headers.get('Content-Type') || 'image/webp', 'Cache-Control': 'public, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff' } });
  }
};
''')
from photos import FILM
from urllib.parse import quote as _q
_cm = lambda f: 'https://commons.wikimedia.org/wiki/File:' + _q(f.replace(' ', '_'))
cr = '# Photo and film credits\n\nThey set a mood. None of the homes are on offer.\n\n## Wikimedia Commons (cropped and resized)\n\n' + ''.join(f'- {v[2]}. Photo: {v[1]}, {v[4]["lic"]}, {_cm(v[4]["file"])}\n' for v in PHOTOS.values() if len(v) > 4)
cr += '\n## Homepage film (shortened, sped up, cropped)\n\n' + ''.join(f'- {by}, {lic}, {src}\n' for by, lic, src in dict.fromkeys((x['by'], x['lic'], _cm(x['file']) if x['kind'] == 'commons' else 'https://mixkit.co/free-stock-video/interior-view-of-a-spacious-modern-kitchen-43033/') for x in FILM if x['kind'] != 'photo'))
cr += '\nLicence texts: https://creativecommons.org/licenses/by-sa/4.0/ , https://creativecommons.org/licenses/by-sa/3.0/ , https://creativecommons.org/licenses/by/3.0/\n\n## Pexels (free to use, https://www.pexels.com/license/)\n\n' + ''.join(f'- {v[2]}. Photo: {v[1]}, https://www.pexels.com/photo/{v[0]}/\n' for v in PHOTOS.values() if len(v) == 4)
open(os.path.join(ROOT, 'assets/media/CREDITS.md'), 'w', encoding='utf-8').write(cr + '\nMap: provinces from Natural Earth (public domain). Font: Inter Tight, SIL Open Font License 1.1.\n')
print('built', len(URLS) * 2, 'pages')
