"""Zgradi spletno stran iz datotek v mapi content/ v mapo dist/.

Zagon:  python build.py
Vsebino urejaš v content/*.json (ali prek Pages CMS), videz v static/style.css.
Nobenih dodatnih knjižnic ni treba namestiti, dovolj je Python 3.
"""
import html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist')
ARTIFACT = '--artifact' in sys.argv  # interna možnost za Claudov predogled
LANG = 'sl'      # trenutni jezik gradnje: 'sl' ali 'en'
PREFIX = ''      # pot do skupnih datotek (slike, style.css); v angleški verziji '../'


def load(name):
    with open(os.path.join(ROOT, 'content', name + '.json'), encoding='utf-8') as f:
        data = json.load(f)
    if LANG == 'en':
        # Angleška besedila so v content/en/. Kar tam manjka (npr. e-pošta), se vzame iz slovenske datoteke.
        path = os.path.join(ROOT, 'content', 'en', name + '.json')
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                merge(data, json.load(f))
    return data


def merge(base, extra):
    """Angleške vrednosti prepišejo slovenske; pri vgnezdenih objektih se zamenjajo samo navedena polja."""
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        elif (isinstance(v, list) and isinstance(base.get(k), list) and len(v) == len(base[k])
              and all(isinstance(x, dict) for x in v + base[k])):
            # Seznam enakih dolžin (npr. poglavja): angleška besedila, slovenske slike in številke.
            for b, x in zip(base[k], v):
                merge(b, x)
        elif v not in ('', None, []):
            base[k] = v
    return base


MONTHS_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
# Pogoste besede v imenih tekem in opombah, ki se v angleški verziji prevedejo samodejno.
RACE_EN = [('DP v sprint triatlonu', 'National Championships, sprint triathlon'),
           ('DP v sprint duatlonu', 'National Championships, sprint duathlon'),
           ('DP v srednjem triatlonu', 'National Championships, middle-distance triathlon'),
           ('DP v standardnem triatlonu', 'National Championships, standard triathlon'),
           ('DP v olimpijskem triatlonu', 'National Championships, olympic triathlon'),
           ('DP v duatlonu', 'National Championships, duathlon'),
           ('Triatlon ', 'Triathlon '), ('državni prvak', 'national champion'),
           ('absolutno', 'overall'), ('svetovno prvenstvo', 'World Championship'), ('evropsko prvenstvo', 'European Championship')]


def date_en(s):
    """17. 10. 2026 -> 17 Oct 2026 (v angleški verziji)."""
    if LANG != 'en':
        return s
    parts = [x.strip() for x in str(s or '').strip().rstrip('.').split('.')]
    if len(parts) == 3 and all(x.isdigit() for x in parts) and 1 <= int(parts[1]) <= 12:
        return f'{int(parts[0])} {MONTHS_EN[int(parts[1]) - 1]} {parts[2]}'
    return s


def race_en(s):
    if LANG != 'en':
        return s
    s = str(s or '')
    # "2. absolutno" -> "2nd overall"
    s = re.sub(r'(\d+)\. absolutno', lambda m: m.group(1) + ({1: 'st', 2: 'nd', 3: 'rd'}.get(int(m.group(1)) % 10, 'th') if int(m.group(1)) % 100 not in (11, 12, 13) else 'th') + ' overall', s)
    for a, b in RACE_EN:
        s = s.replace(a, b)
    return s


# Angleški prevodi fiksnih napisov. Besedila strani so v content/en/*.json.
EN = {
    'Matevž Nunar · Triatlon · Trenerstvo za vzdržljivostne športe': 'Matevž Nunar · Triathlon · Endurance sports coaching',
    'Trener za triatlon, tek in kolesarjenje': 'Triathlon, running and cycling coach',
    'Domov': 'Home', 'Moja zgodba': 'My story', 'Rezultati': 'Results', 'Trenerstvo': 'Coaching',
    'Partnerji': 'Partners', 'Galerija': 'Gallery', 'Kontakt': 'Contact', 'Meni': 'Menu',
    'Za partnerje': 'For partners', 'Profesionalni triatlonec in trener': 'Professional triathlete and coach',
    'Matevž Nunar, profesionalni triatlonec in trener.': 'Matevž Nunar, professional triathlete and coach.',
    'Treniraj z mano': 'Train with me', 'Zadnji rezultat': 'Latest result', 'Vsi rezultati': 'All results',
    'Plavanje': 'Swim', 'Kolo': 'Bike', 'Tek': 'Run', 'plavanje': 'swim', 'kolo': 'bike', 'tek': 'run',
    'moj čas': 'my time', 'O meni': 'About me', 'Za sponzorje in partnerje': 'For sponsors and partners',
    'Srednja triatlonska razdalja': 'Middle triathlon distance', 'Foto': 'Photo',
    'Portret Matevža Nunarja': 'Portrait of Matevž Nunar',
    'Mesto': 'Place', 'Datum': 'Date', 'Tekma': 'Race', 'Čas': 'Time', 'Plavanje / kolo / tek': 'Swim / bike / run',
    'Poglej pakete': 'See packages', 'Brezplačen posvet': 'Free consultation', 'Kdo te bo vodil': 'Your coach',
    'Priporočeno': 'Recommended', 'mesec': 'month', 'Izberi': 'Choose', 'Paketi in cene': 'Packages and prices',
    'Plan': 'Plan', 'Brez sprotnega vodenja': 'Without ongoing coaching', 'Kako poteka': 'How it works',
    'Od posveta do prvega plana': 'From consultation to your first plan', 'Pogoji': 'Terms', 'Brez vezave': 'No lock-in',
    'Rezerviraj brezplačen posvet': 'Book a free consultation', 'Sodelujva': "Let's work together",
    'Pošlji povpraševanje': 'Send an enquiry', 'E-pošta': 'Email', 'Telefon': 'Phone',
    'Matevž Nunar na Stravi': 'Matevž Nunar on Strava', 'Pošlji sporočilo': 'Send a message',
    'Ime in priimek': 'Full name', 'Podjetje': 'Company', 'Zanima me': "I'm interested in",
    'Sponzorstvo': 'Sponsorship', 'Mediji': 'Media', 'Drugo': 'Other', 'Sporočilo': 'Message', 'Pošlji': 'Send',
    'Vpiši ime in veljaven e-poštni naslov.': 'Enter your name and a valid email address.',
    'Obrazec še ni povezan. Piši mi na': 'The form is not connected yet. Email me at',
    'Pošiljam ...': 'Sending…',
    'Hvala! Sporočilo je poslano, odgovorim v kratkem.': 'Thank you. Your message has been sent and I will reply soon.',
    'Sporočila ni bilo mogoče poslati. Piši mi na': 'The message could not be sent. Email me at',
    'Zakaj z mano': 'Why train with me', 'Svetla ali temna tema': 'Light or dark theme', 'Kaj partner dobi': 'What a partner gets', 'Fotografija': 'Photo',
}

SITE = 'https://matevznunar.si'
# Opisi strani za Google (prikažejo se pod povezavo v zadetkih).
TITLE_OVERRIDE = {'trenerstvo.html': 'Matevž Nunar · Triatlon · Trenerstvo za vzdržljivostne športe'}

DESC = {
    'sl': {
        'index.html': 'Matevž Nunar, profesionalni triatlonec in trener. Magister športne znanosti in zmagovalec Challenge Peguera-Mallorca 2026. Individualni načrti treninga za triatlon.',
        'zgodba.html': 'Pot Matevža Nunarja od 15 let nogometa do prve profesionalne zmage v triatlonu: poškodbe, vrnitev in zmaga na Challenge Peguera-Mallorca 2026.',
        'rezultati.html': 'Rezultati Matevža Nunarja: profesionalne tekme na srednji razdalji, državni naslovi v triatlonu in tekme sezone 2027.',
        'trenerstvo.html': 'Online trener za triatlon, tek in kolesarjenje: magister športne znanosti in profesionalni triatlonec. Osebni načrti treninga, plani od 49 € in brezplačen 20-minutni posvet.',
        'partnerji.html': 'Sponzorstvo in partnerstva s profesionalnim triatloncem Matevžem Nunarjem: mednarodne tekme Ironman 70.3 in T100, vsebine in skupne aktivnosti.',
        'galerija.html': 'Fotografije Matevža Nunarja s tekem in treningov.',
        'kontakt.html': 'Kontakt za trenerstvo, sponzorstvo in medije: Matevž Nunar, profesionalni triatlonec in trener.',
    },
    'en': {
        'index.html': 'Matevž Nunar, professional triathlete and coach. Master of sport science and winner of Challenge Peguera-Mallorca 2026. Individual triathlon training plans.',
        'zgodba.html': 'Matevž Nunar’s path from 15 years of football to his first professional triathlon win: injuries, a comeback and victory at Challenge Peguera-Mallorca 2026.',
        'rezultati.html': 'Matevž Nunar’s results: professional middle-distance races, national triathlon titles and the races of the 2027 season.',
        'trenerstvo.html': 'Online triathlon, running and cycling coach: a sport scientist and professional triathlete. Personal training plans, plans from €49 and a free 20-minute consultation.',
        'partnerji.html': 'Sponsorship and partnerships with professional triathlete Matevž Nunar: international Ironman 70.3 and T100 races, content and joint activities.',
        'galerija.html': 'Photos of Matevž Nunar from races and training.',
        'kontakt.html': 'Contact for coaching, sponsorship and media: Matevž Nunar, professional triathlete and coach.',
    },
}


def url(f, lang):
    """Javni naslov strani (Cloudflare streže strani brez končnice .html)."""
    path = '' if f == 'index.html' else f[:-5]
    return f'{SITE}/{"en/" if lang == "en" else ""}{path}'



def t(s):
    """Prevod fiksnih napisov na strani (gumbi, meni, naslovi stolpcev)."""
    return EN.get(s, s) if LANG == 'en' else s


def e(s):
    return html.escape(str(s or ''), quote=True)


def paras(text):
    """Besedilo z delitvijo na odstavke (prazna vrstica) pretvori v <p>."""
    parts = [p.strip() for p in str(text or '').replace('\r', '').split('\n\n') if p.strip()]
    return '\n'.join(f'<p>{e(p)}</p>' for p in parts)


def img(path):
    return e(PREFIX + str(path or '').lstrip('/'))


PAGES = [
    ('index.html', 'Domov'),
    ('zgodba.html', 'Moja zgodba'),
    ('rezultati.html', 'Rezultati'),
    ('trenerstvo.html', 'Trenerstvo'),
    ('partnerji.html', 'Partnerji'),
    ('galerija.html', 'Galerija'),
    ('kontakt.html', 'Kontakt'),
]

K = {}  # kontaktni podatki; naložijo se za vsak jezik posebej v main()

# Zastavici za izbiro jezika (preprosti SVG-ji, da delujejo tudi v Windows, kjer emoji zastav ni).
FLAG_SL = ('<svg viewBox="0 0 30 20" width="24" height="16" aria-hidden="true"><rect width="30" height="20" fill="#fff"/>'
           '<rect y="6.67" width="30" height="6.67" fill="#0057b8"/><rect y="13.33" width="30" height="6.67" fill="#ed1c24"/>'
           '<path d="M6 4h6v4.5c0 2.2-1.4 3.6-3 4.3-1.6-.7-3-2.1-3-4.3z" fill="#0057b8" stroke="#ed1c24" stroke-width=".6"/>'
           '<path d="M6.6 10.2 8 7.6l1 1.6 1-1.6 1.4 2.6z" fill="#fff"/></svg>')
FLAG_EN = ('<svg viewBox="0 0 60 40" width="24" height="16" aria-hidden="true"><rect width="60" height="40" fill="#012169"/>'
           '<path d="M0 0l60 40M60 0L0 40" stroke="#fff" stroke-width="8"/><path d="M0 0l60 40M60 0L0 40" stroke="#c8102e" stroke-width="3"/>'
           '<path d="M30 0v40M0 20h60" stroke="#fff" stroke-width="12"/><path d="M30 0v40M0 20h60" stroke="#c8102e" stroke-width="7"/></svg>')


def links(cur):
    return '\n'.join(
        f'<li><a href="{f}"{" aria-current=" + chr(34) + "page" + chr(34) if f == cur else ""}>{t(label)}</a></li>'
        for f, label in PAGES)


def lang_switch(cur):
    sl_href = ('../' if LANG == 'en' else '') + cur
    en_href = ('' if LANG == 'en' else 'en/') + cur
    return (f'<span class="lang">'
            f'<a href="{sl_href}" hreflang="sl" lang="sl" title="Slovenščina"{" aria-current=" + chr(34) + "true" + chr(34) if LANG == "sl" else ""}>{FLAG_SL}<span>SLO</span></a>'
            f'<a href="{en_href}" hreflang="en" lang="en" title="English"{" aria-current=" + chr(34) + "true" + chr(34) if LANG == "en" else ""}>{FLAG_EN}<span>ENG</span></a>'
            f'</span>')


THEME_BTN = lambda: (f'<button class="theme" type="button" aria-label="{t("Svetla ali temna tema")}" title="{t("Svetla ali temna tema")}">'
    '<svg class="i-sun" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/>'
    '<g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></g></svg>'
    '<svg class="i-moon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M20.5 14.6A8.6 8.6 0 0 1 9.4 3.5a8.6 8.6 0 1 0 11.1 11.1z"/></svg>'
    '</button>')

# Pred izrisom strani nastavi shranjeno temo (brez utripa).
THEME_HEAD = "<script>try{if(localStorage.getItem('theme')==='light')document.documentElement.dataset.theme='light'}catch(e){}</script>\n"
THEME_JS = ("<script>document.querySelectorAll('.theme').forEach(function(b){b.addEventListener('click',function(){"
    "var d=document.documentElement,l=d.dataset.theme!=='light';if(l)d.dataset.theme='light';else delete d.dataset.theme;"
    "try{localStorage.setItem('theme',l?'light':'dark')}catch(e){}})})</script>\n")


def nav(cur):
    lang = lang_switch(cur) + THEME_BTN()
    return f'''<header class="nav">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="{t('Domov')}"><img src="{PREFIX}img/logo-white.png" alt="MN" width="67" height="28"></a>
    <div class="menu"><ul>{links(cur)}</ul>{lang}</div>
    <details class="burger"><summary>{t('Meni')}</summary><nav aria-label="{t('Meni')}"><ul>{links(cur)}</ul>{lang}</nav></details>
  </div>
</header>'''


def footer():
    items = [f'<a href="kontakt.html">{e(K["email"])}</a>']
    if K.get('instagram'):
        items.append(f'<a href="{e(K["instagram"])}" target="_blank" rel="noopener">Instagram</a>')
    if K.get('tiktok'):
        items.append(f'<a href="{e(K["tiktok"])}" target="_blank" rel="noopener">TikTok</a>')
    if K.get('strava'):
        items.append(f'<a href="{e(K["strava"])}" target="_blank" rel="noopener">Strava</a>')
    items.append(f'<a href="partnerji.html">{t("Za partnerje")}</a>')
    return f'''<footer>
  <div class="wrap">
    <span>© 2026 Matevž Nunar · {t('Profesionalni triatlonec in trener')}</span>
    <span class="foot-nav">{''.join(items)}</span>
  </div>
</footer>'''


# Kje na posamezni naslovni fotografiji je bistveni del (x% y%).
HERO_POS = {'img/ph-partner.webp': '50% 6%', 'img/ph-galerija.webp': '25% 58%', 'img/ph-rezultati.webp': '50% 35%'}


def page_hero(eyebrow, title, image, pos=None):
    pos = pos or HERO_POS.get(image, '50% 50%')
    return f'''<section class="page-hero">
  <img src="{img(image)}" alt="Matevž Nunar · {e(title)}" style="object-position:{pos}">
  <div class="wrap"><p class="eyebrow">{e(eyebrow)}</p><h1>{e(title)}</h1></div>
</section>'''


# ---------------- strani ----------------
def page_home():
    d = load('domov'); z = d['zadnji_rezultat']
    dokazi = load('trenerstvo').get('dokazi') or []
    creds = ''.join(f'<div><b>{e(x["vrednost"])}</b><span>{e(x["opis"])}</span></div>' for x in dokazi)
    creds = f'''
<section class="home-creds" aria-label="{t('Zakaj z mano')}"><div class="wrap"><div class="creds">{creds}</div></div></section>''' if creds else ''
    posvet = f'''
<section class="coach-cta"><div class="wrap">
  <div><p class="eyebrow">{t('Trenerstvo')}</p><h2>{e(d['posvet_naslov'])}</h2><p class="lead">{e(d.get('posvet_besedilo'))}</p></div>
  <div class="cta"><a class="btn primary" href="kontakt.html">{t('Rezerviraj brezplačen posvet')}</a><a class="btn" href="trenerstvo.html#paketi">{t('Poglej pakete')}</a></div>
</div></section>''' if d.get('posvet_naslov') else ''
    teasers = ''.join(
        f'<a class="teaser" href="{href}"><img src="{img(d[key]["slika"])}" alt="{label}" loading="lazy"><h3>{label}</h3><p>{e(d[key]["besedilo"])}</p></a>'
        for href, key, label in [('zgodba.html', 'kartica_zgodba', t('Moja zgodba')),
                                 ('rezultati.html', 'kartica_rezultati', t('Rezultati')),
                                 ('trenerstvo.html', 'kartica_trenerstvo', t('Trenerstvo'))])
    ime = '<br>'.join(e(w) for w in d['ime'].split(' ', 1))
    return f'''<header class="hero" id="top">
  <img src="{img(d['slika'])}" alt="{e(d['ime'])}" fetchpriority="high">
  <div class="wrap">
    <p class="role">{e(d['vloga'])}</p>
    <h1>{ime}</h1>
    <p class="motto">{e(d['moto_1'])} <em>{e(d['moto_2'])}</em></p>
    <div class="cta"><a class="btn primary" href="trenerstvo.html">{t('Treniraj z mano')}</a><a class="btn" href="partnerji.html">{t('Za partnerje')}</a></div>
  </div>
</header>
<section class="latest" aria-label="{t('Zadnji rezultat')}">
  <div class="wrap">
    <div class="place">{e(z['mesto'])}<small>.</small></div>
    <div class="lt-main">
      <p class="eyebrow">{t('Zadnji rezultat')} · {e(z['datum'])}</p>
      <h3>{e(z['naslov'])}</h3>
      <p class="meta">{e(z['opis'])}</p>
    </div>
    <dl class="splits"><div><dt>{t('Plavanje')}</dt><dd>{e(z['plavanje'])}</dd></div><div><dt>{t('Kolo')}</dt><dd>{e(z['kolo'])}</dd></div><div><dt>{t('Tek')}</dt><dd>{e(z['tek'])}</dd></div></dl>
    <a class="lt-link" href="rezultati.html">{t('Vsi rezultati')} →</a>
  </div>
</section>{creds}
<section>
  <div class="wrap">
    <p class="eyebrow">{t('O meni')}</p>
    <h2>{e(d['uvod_naslov'])}</h2>
    <p class="lead" style="margin-top:22px">{e(d['uvod'])}</p>
    <div class="teasers">{teasers}</div>
  </div>
</section>{posvet}
<section class="band">
  <div class="wrap">
    <h2>{e(d['pasica'])}</h2>
    <div class="cta" style="margin-top:0"><a class="btn primary" href="partnerji.html">{t('Za sponzorje in partnerje')}</a><a class="btn" href="kontakt.html">{t('Kontakt')}</a></div>
  </div>
</section>'''


def page_story():
    d = load('zgodba'); r = d['razdalja']
    ch = []
    for i, p in enumerate(d['poglavja']):
        extra = ''
        if i == len(d['poglavja']) - 1:
            extra = f'''<div class="distance" aria-label="{t('Srednja triatlonska razdalja')}">
            <div><b>{e(r['plavanje'])}</b><span>{t('plavanje')}</span></div><div><b>{e(r['kolo'])}</b><span>{t('kolo')}</span></div>
            <div><b>{e(r['tek'])}</b><span>{t('tek')}</span></div><div><b>{e(r['cas'])}</b><span>{t('moj čas')}</span></div></div>'''
        if p.get('slika'):
            opis = p.get('slika_opis') or ''
            extra += (f'<figure class="ch-photo"><img src="{img(p["slika"])}" alt="{e(opis or p["naslov"])}" loading="lazy">'
                      + (f'<figcaption>{e(opis)}</figcaption>' if opis else '') + '</figure>')
        ch.append(f'''<article class="chapter"><span class="yr">{e(p['oznaka'])}</span><h3>{e(p['naslov'])}</h3>
          <div class="prose">{paras(p['besedilo'])}</div>{extra}</article>''')
    cap = f'<figcaption>{t("Foto")}: {e(d["portret_avtor"])}</figcaption>' if d.get('portret_avtor') else ''
    return page_hero(t('Moja zgodba'), d['naslov'], d['slika']) + f'''
<section><div class="wrap"><div class="story-grid" style="margin-top:0">
  <figure><img src="{img(d['portret'])}" alt="{t('Portret Matevža Nunarja')}">{cap}</figure>
  <div class="chapters">{''.join(ch)}</div>
</div></div></section>'''


def page_results():
    d = load('rezultati')
    pro = ''.join(
        f'<tr{" class=" + chr(34) + "win" + chr(34) if str(x["mesto"]).strip() == "1" else ""}><td class="pos">{e(x["mesto"])}.</td><td class="num">{e(date_en(x["datum"]))}</td>'
        f'<td class="race">{e(x["tekma"])}</td><td class="t" data-l="{t("Čas")}">{e(x["cas"])}</td><td class="t sp" data-l="{t("Plavanje / kolo / tek")}"><small>{e(x["plavanje"])} / {e(x["kolo"])} / {e(x["tek"])}</small></td></tr>'
        for x in d['profesionalne'])
    dp = ''.join(
        f'<tr{" class=" + chr(34) + "win" + chr(34) if str(x["mesto"]).strip() == "1" else ""}><td class="pos">{e(x["mesto"])}.</td><td class="num">{e(date_en(x["datum"]))}</td>'
        f'<td class="race">{e(race_en(x["tekma"]))}{" · " + e(race_en(x["opomba"])) if x.get("opomba") else ""}</td><td class="t" data-l="{t("Čas")}">{e(x["cas"])}</td></tr>'
        for x in d['drzavna'])
    nxt = ''.join(
        f'<div><span>{e(x["serija"])}{" · " + e(date_en(x["datum"])) if x.get("datum") else ""}</span><b>{e(x["tekma"])}</b></div>'
        for x in d['prihajajoce'])
    note = f'<p class="note">{e(d["opomba"])}</p>' if d.get('opomba') else ''
    return page_hero(t('Rezultati'), d['naslov'], d['slika']) + f'''
<section><div class="wrap">
  <div class="tbl-wrap"><table class="res">
    <thead><tr><th>{t('Mesto')}</th><th>{t('Datum')}</th><th>{t('Tekma')}</th><th>{t('Čas')}</th><th>{t('Plavanje / kolo / tek')}</th></tr></thead>
    <tbody>{pro}</tbody></table></div>
  <h3 class="subhead">{e(d['drzavna_naslov'])}</h3>
  <div class="tbl-wrap"><table class="res">
    <thead><tr><th>{t('Mesto')}</th><th>{t('Datum')}</th><th>{t('Tekma')}</th><th>{t('Čas')}</th></tr></thead>
    <tbody>{dp}</tbody></table></div>
  <h3 class="subhead">{e(d['sezona_naslov'])}</h3>
  <div class="next">{nxt}</div>{note}
</div></section>'''


def page_coach():
    d = load('trenerstvo')
    pillars = ''.join(f'<li><b>{e(p["naslov"])}</b><span>{e(p["besedilo"])}</span></li>' for p in d['stebri'])
    return page_hero(d.get('nadnaslov') or t('Trenerstvo'), d['naslov'], d['slika']) + f'''
<section><div class="wrap split">
  <div>
    <p class="eyebrow">{t('Trenerstvo')}</p><h2>{e(d['podnaslov'])}</h2>
    <div class="prose" style="margin-top:22px">{paras(d['besedilo'])}</div>
    <ul class="pillars">{pillars}</ul>
    <div class="cta"><a class="btn primary" href="#paketi">{t('Poglej pakete')}</a><a class="btn" href="kontakt.html">{t('Brezplačen posvet')}</a></div>
  </div>
  <img src="{img(d['slika_ob_besedilu'])}" alt="Matevž Nunar · {t('Trenerstvo')}" loading="lazy">
</div></section>''' + coach_offer(d)


def coach_offer(d):
    """Dokazi strokovnosti, paketi, plani, potek in pogoji na strani Trenerstvo."""
    out = ''
    if d.get('dokazi'):
        creds = ''.join(f'<div><b>{e(x["vrednost"])}</b><span>{e(x["opis"])}</span></div>' for x in d['dokazi'])
        out += f'\n<section class="band creds-band" aria-label="{t('Kdo te bo vodil')}"><div class="wrap"><div class="creds">{creds}</div></div></section>'
    if d.get('paketi'):
        cards = ''
        for p in d['paketi']:
            feat = bool(p.get('priporoceno'))
            items = ''.join(f'<li>{e(x)}</li>' for x in p.get('vkljuceno') or [])
            badge = f'<p class="badge">{t("Priporočeno")}</p>' if feat else ''
            cards += (f'<article class="pkg{" featured" if feat else ""}">{badge}<h3>{e(p["ime"])}</h3>'
                      f'<p class="price">{e(p["cena"])}<small> / {t("mesec")}</small></p><p class="for">{e(p.get("za_koga"))}</p>'
                      f'<ul>{items}</ul><a class="btn{" primary" if feat else ""}" href="kontakt.html">{t("Izberi")} {e(p["ime"])}</a></article>')
        note = f'<p class="note">{e(d["popusti"])}</p>' if d.get('popusti') else ''
        out += f'''
<section id="paketi"><div class="wrap">
  <p class="eyebrow">{t('Paketi in cene')}</p><h2>{e(d.get('paketi_naslov'))}</h2>
  <p class="lead" style="margin-top:22px">{e(d.get('paketi_besedilo'))}</p>
  <div class="pkgs">{cards}</div>{note}
</div></section>'''
    if d.get('plani'):
        cards = ''.join(f'<div><span>{t("Plan")}</span><b>{e(x["trajanje"])}</b><em>{e(x["cena"])}</em></div>' for x in d['plani'])
        out += f'''
<section class="results"><div class="wrap">
  <p class="eyebrow">{t('Brez sprotnega vodenja')}</p><h2>{e(d.get('plani_naslov'))}</h2>
  <p class="lead" style="margin-top:22px">{e(d.get('plani_besedilo'))}</p>
  <div class="next plans">{cards}</div>
</div></section>'''
    if d.get('koraki') or d.get('pogoji'):
        steps = ''.join(f'<li><b>{e(x["naslov"])}</b><span>{e(x["besedilo"])}</span></li>' for x in d.get('koraki') or [])
        out += f'''
<section><div class="wrap split" style="align-items:start">
  <div><p class="eyebrow">{t('Kako poteka')}</p><h2>{t('Od posveta do prvega plana')}</h2><ol class="steps">{steps}</ol></div>
  <div><p class="eyebrow">{t('Pogoji')}</p><h2>{t('Brez vezave')}</h2><div class="prose" style="margin-top:22px;color:var(--muted)">{paras(d.get('pogoji'))}</div></div>
</div></section>'''
    if d.get('vprasanja'):
        qs = ''.join(f'<details class="faq-item"><summary>{e(q["vprasanje"])}</summary><div class="prose"><p>{e(q["odgovor"])}</p></div></details>'
                     for q in d['vprasanja'])
        ld = json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q['vprasanje'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['odgovor']}}
            for q in d['vprasanja']]}, ensure_ascii=False)
        out += f'''
<section id="vprasanja"><div class="wrap">
  <p class="eyebrow">{t('Trenerstvo')}</p><h2>{e(d.get('vprasanja_naslov'))}</h2>
  <div class="faq">{qs}</div>
</div></section>
<script type="application/ld+json">{ld}</script>'''
    if d.get('poziv'):
        out += f'''
<section class="band"><div class="wrap">
  <h2>{e(d['poziv'])}</h2>
  <div class="cta" style="margin-top:0"><a class="btn primary" href="kontakt.html">{t('Rezerviraj brezplačen posvet')}</a></div>
</div></section>'''
    return out


def page_partners():
    d = load('partnerji')
    if d.get('partnerji'):
        logos = ''.join(
            (f'<a href="{e(p["povezava"])}" target="_blank" rel="noopener">' if p.get('povezava') else '<span>')
            + (f'<img src="{img(p["logo"])}" alt="{e(p["ime"])}" loading="lazy">' if p.get('logo')
               else f'<b class="pname">{e(p["ime"])}{"<small>" + e(p["opis"]) + "</small>" if p.get("opis") else ""}</b>')
            + ('</a>' if p.get('povezava') else '</span>')
            for p in d['partnerji'])
        logos = f'<div class="logos">{logos}</div>'
    else:
        logos = f'<p class="empty">{e(d["prazno"])}</p>'
    return page_hero(t('Za sponzorje in partnerje'), d['naslov'], d['slika']) + f'''
<section><div class="wrap">
  <div class="partner-grid" style="margin-top:0">
    <div class="prose">{paras(d['besedilo'])}</div>
    <div><h3>{t('Sodelujva')}</h3><p style="color:var(--muted);margin-top:10px">{e(d['poziv'])}</p>
      <div class="cta"><a class="btn primary" href="kontakt.html">{t('Pošlji povpraševanje')}</a></div></div>
  </div>
  <h3 class="subhead">{t('Partnerji')}</h3>
  {logos}
</div></section>''' + (f'''
<section class="results"><div class="wrap">
  <p class="eyebrow">{t('Za sponzorje in partnerje')}</p><h2>{e(d.get('ponudba_naslov') or t('Kaj partner dobi'))}</h2>
  <ul class="offer">{''.join(f'<li><b>{e(x["naslov"])}</b><span>{e(x["besedilo"])}</span></li>' for x in d['ponudba'])}</ul>
  <div class="cta"><a class="btn primary" href="kontakt.html">{t('Pošlji povpraševanje')}</a></div>
</div></section>''' if d.get('ponudba') else '')


GAL_PATTERN = ['a', 'b', 'c', 'c', 'c', 'd', 'e']


def page_gallery():
    d = load('galerija')
    n = len(d['slike'])
    full = n - n % len(GAL_PATTERN)
    # Zadnja vrsta naj bo vedno polna, ne glede na število fotografij.
    tail = {0: [], 1: ['w'], 2: ['d', 'e'], 3: ['c', 'c', 'c'], 4: ['a', 'b', 'd', 'e'],
            5: ['a', 'b', 'c', 'c', 'c'], 6: ['d', 'e', 'c', 'c', 'c', 'w']}[n % len(GAL_PATTERN)]
    cls = [GAL_PATTERN[i % len(GAL_PATTERN)] for i in range(full)] + tail
    # Na telefonu sta manjši sliki (c) v paru; liha zadnja v nizu gre čez celo širino.
    run = 0
    for i, c in enumerate(cls):
        run = run + 1 if c == 'c' else 0
        if c == 'c' and (i + 1 == len(cls) or cls[i + 1] != 'c') and run % 2:
            cls[i] = 'c cl'
    imgs = '\n'.join(
        f'<img class="{cls[i]}" src="{img(x["slika"])}" alt="{e(x.get("opis"))}" loading="lazy">'
        for i, x in enumerate(d['slike']))
    note = f'<p class="note">{e(d["avtorji"])}</p>' if d.get('avtorji') else ''
    return page_hero(t('Galerija'), d['naslov'], d['slika']) + f'''
<section><div class="wrap">
  <div class="gallery big" style="margin-top:0">{imgs}</div>{note}
</div></section>'''


def page_contact():
    d = K
    tel = ''.join(ch for ch in d['telefon'] if ch.isdigit() or ch == '+')
    items = [(t('E-pošta'), f'<a href="mailto:{e(d["email"])}">{e(d["email"])}</a>'),
             (t('Telefon'), f'<a href="tel:{e(tel)}">{e(d["telefon"])}</a>')]
    if d.get('instagram'):
        handle = '@' + d['instagram'].rstrip('/').split('/')[-1].split('?')[0]
        items.append(('Instagram', f'<a href="{e(d["instagram"])}" target="_blank" rel="noopener">{e(handle)}</a>'))
    if d.get('tiktok'):
        handle = '@' + d['tiktok'].rstrip('/').split('/')[-1].split('?')[0].lstrip('@')
        items.append(('TikTok', f'<a href="{e(d["tiktok"])}" target="_blank" rel="noopener">{e(handle)}</a>'))
    if d.get('strava'):
        items.append(('Strava', f'<a href="{e(d["strava"])}" target="_blank" rel="noopener">{t('Matevž Nunar na Stravi')}</a>'))
    lst = ''.join(f'<div><span>{k}</span>{v}</div>' for k, v in items)
    key = e(d.get('web3forms_kljuc', ''))
    return page_hero(t('Kontakt'), d['naslov'], d['slika']) + f'''
<section><div class="wrap contact-grid">
  <div class="contact-list">{lst}</div>
  <form id="contact-form" novalidate data-key="{key}">
    <h3>{t('Pošlji sporočilo')}</h3>
    <label for="f-name">{t('Ime in priimek')}<input id="f-name" name="name" required autocomplete="name"></label>
    <label for="f-company">{t('Podjetje')}<input id="f-company" name="company" autocomplete="organization"></label>
    <label for="f-email">{t('E-pošta')}<input id="f-email" name="email" type="email" required autocomplete="email"></label>
    <label for="f-type">{t('Zanima me')}<select id="f-type" name="subject"><option>{t('Trenerstvo')}</option><option>{t('Sponzorstvo')}</option><option>{t('Mediji')}</option><option>{t('Drugo')}</option></select></label>
    <label for="f-msg">{t('Sporočilo')}<textarea id="f-msg" name="message"></textarea></label>
    <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
    <button class="btn primary" type="submit">{t('Pošlji')}</button>
    <p id="form-msg" role="status"></p>
  </form>
</div></section>
<script>
(function(){{
  var form=document.getElementById('contact-form'), msg=document.getElementById('form-msg');
  form.addEventListener('submit',function(ev){{
    ev.preventDefault();
    var name=form.name.value.trim(), email=form.email.value.trim();
    if(!name||email.indexOf('@')<1){{msg.textContent='{t("Vpiši ime in veljaven e-poštni naslov.")}';return;}}
    var key=form.dataset.key;
    if(!key){{msg.textContent='{t("Obrazec še ni povezan. Piši mi na")} {e(d["email"])}.';return;}}
    var data=new FormData(form); data.append('access_key',key); data.set('subject','Spletna stran: '+form.subject.value);
    msg.textContent='{t("Pošiljam ...")}';
    fetch('https://api.web3forms.com/submit',{{method:'POST',body:data}}).then(function(r){{return r.json();}}).then(function(j){{
      if(j.success){{form.reset();msg.textContent='{t("Hvala! Sporočilo je poslano, odgovorim v kratkem.")}';}}
      else{{msg.textContent='{t("Sporočila ni bilo mogoče poslati. Piši mi na")} {e(d["email"])}.';}}
    }}).catch(function(){{msg.textContent='{t("Sporočila ni bilo mogoče poslati. Piši mi na")} {e(d["email"])}.';}});
  }});
}})();
</script>'''


BODIES = {
    'index.html': (page_home, ''),
    'zgodba.html': (page_story, 'Moja zgodba'),
    'rezultati.html': (page_results, 'Rezultati'),
    'trenerstvo.html': (page_coach, 'Trenerstvo'),
    'partnerji.html': (page_partners, 'Partnerji'),
    'galerija.html': (page_gallery, 'Galerija'),
    'kontakt.html': (page_contact, 'Kontakt'),
}

HEAD_LINKS = lambda: f'''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@600;800;900&family=Figtree:wght@400;500;600&family=JetBrains+Mono:wght@400;600;700&display=swap">
<link rel="stylesheet" href="{PREFIX}style.css">'''


GSC_META = '<meta name="google-site-verification" content="tAp2WhsfYMvxifzTq38H6NqMHjYwJYqPmK_GqGrgkFU">\n'


def person_ld():
    """Opis osebe za Google (strukturirani podatki), samo na naslovnici."""
    d = load('domov')
    same = [K[k] for k in ('instagram', 'tiktok', 'strava') if K.get(k)]
    data = {
        '@context': 'https://schema.org', '@type': 'Person', 'name': d['ime'], 'url': url('index.html', LANG),
        'image': f'{SITE}/img/portrait.webp', 'jobTitle': t('Profesionalni triatlonec in trener'),
        'description': DESC[LANG]['index.html'], 'email': 'mailto:' + K['email'], 'sameAs': same,
        'knowsAbout': ['Triathlon', 'Exercise physiology', 'Endurance training'],
        'hasCredential': {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'degree',
                          'name': "Master's degree in sport science (sports physiology)"},
        'award': ['Challenge Peguera-Mallorca 2026, 1st place (professional)', 'Slovenian triathlete of the year 2024'],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'


def sitemap():
    rows = []
    for f, _ in PAGES:
        for lang in ('sl', 'en'):
            alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(f, l)}"/>' for l in ('sl', 'en'))
            rows.append(f'<url><loc>{url(f, lang)}</loc>{alts}</url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(rows) + '\n</urlset>\n')


def render(f):
    fn, title = BODIES[f]
    title = (t(TITLE_OVERRIDE[f]) if f in TITLE_OVERRIDE else f'{t(title)} · Matevž Nunar') if title else f"Matevž Nunar · {t('Profesionalni triatlonec in trener')}"
    other = ('../' if LANG == 'en' else 'en/') + f
    desc = DESC[LANG].get(f) or t('Matevž Nunar, profesionalni triatlonec in trener.')
    alt = (f'<link rel="canonical" href="{url(f, LANG)}">\n'
           f'<link rel="alternate" hreflang="sl" href="{url(f, "sl")}">\n'
           f'<link rel="alternate" hreflang="en" href="{url(f, "en")}">\n'
           f'<link rel="alternate" hreflang="x-default" href="{url(f, "sl")}">\n')
    og = (f'<meta property="og:type" content="{"profile" if f == "index.html" else "website"}">\n'
          f'<meta property="og:site_name" content="Matevž Nunar">\n'
          f'<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">\n'
          f'<meta property="og:url" content="{url(f, LANG)}">\n<meta property="og:image" content="{SITE}/img/og.jpg">\n'
          f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
          f'<meta property="og:locale" content="{"en_GB" if LANG == "en" else "sl_SI"}">\n'
          f'<meta name="twitter:card" content="summary_large_image">\n')
    head = (f'<title>{e(title)}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<meta name="description" content="{e(desc)}">\n'
            f'{GSC_META if f == "index.html" else ""}{alt}{og}{person_ld() if f == "index.html" else ""}<link rel="icon" href="{PREFIX}img/logo-black.png">\n{THEME_HEAD}{HEAD_LINKS()}\n')
    main = f'{nav(f)}\n<main>\n{fn()}\n</main>\n{footer()}\n'
    if ARTIFACT and f == 'index.html':
        return head + main
    return (f'<!doctype html>\n<html lang="{LANG}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            + head + '</head>\n<body>\n' + main + THEME_JS + '</body>\n</html>\n')


def main():
    global LANG, PREFIX, K
    out = OUT + ('-artifact' if ARTIFACT else '')
    # Prepiše obstoječe datoteke (ne briše mape, da deluje tudi, ko je stran odprta v brskalniku).
    shutil.copytree(os.path.join(ROOT, 'static'), out, dirs_exist_ok=True)
    # Slovenska verzija gre v dist/, angleška v dist/en/ (slike in style.css si delita).
    for LANG, PREFIX, folder in [('sl', '', out), ('en', '../', os.path.join(out, 'en'))]:
        os.makedirs(folder, exist_ok=True)
        K = load('kontakt')
        for f, _ in PAGES:
            with open(os.path.join(folder, f), 'w', encoding='utf-8') as fh:
                fh.write(render(f))
    with open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8') as fh:
        fh.write(sitemap())
    with open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    print('Stran zgrajena v', os.path.relpath(out, ROOT), 'in', os.path.relpath(os.path.join(out, 'en'), ROOT))


if __name__ == '__main__':
    main()
