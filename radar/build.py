"""Builds the Olympic Radar site from data.json and strings.json: Hebrew at the root, English under en/.

  python3 src/la2028/radar/build.py            writes out/ (the real site: clean addresses, GA tag)
  python3 src/la2028/radar/build.py preview    writes preview/: the same pages as ONE page that switches on
                                               the #name in the address, no GA. For a private draft link.

Pages: home (the main radar, all sports), judo/, floor/, rhythmic/, sailing/, cycling/, and under judo j/<judoka>/, w/<weight>/, e/ and e/<event id>/, how/. One template per page kind below,
all text in strings.json, look in site.css, the line chart in site.js.
"""
import html, json, os, re, shutil, sys
from datetime import date
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
import hashlib
# short hash of the look files, added to their links so browsers drop an old cached copy
VER = hashlib.md5(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('site.css', 'site.js'))).hexdigest()[:8]
PREVIEW = len(sys.argv) > 1 and sys.argv[1] == 'preview'
OUT = os.path.join(HERE, 'preview' if PREVIEW else 'out')
BUNDLE = []
BASE = 'https://israelolympicsradar.yonatanback.com'      # radar.yonatanback.com, the first address, forwards here
GA = 'G-ZHETPL7EV5'
D = json.load(open(os.path.join(HERE, 'data.json')))
S = json.load(open(os.path.join(HERE, 'strings.json')))
# floor (gymnastics), from floor/floor_data.py. The main radar adds it to judo; it has its own page, floor/.
FP = os.path.join(HERE, 'floor.json')
F = json.load(open(FP)) if os.path.exists(FP) else None
# windsurfing, from sailing/sail_data.py, page sailing/
WP = os.path.join(HERE, 'sail.json')
W = json.load(open(WP)) if os.path.exists(WP) else None
# rhythmic gymnastics (the Israeli group), from rhythmic/rhythmic_data.py, page rhythmic/
RP = os.path.join(HERE, 'rhythmic.json')
G = json.load(open(RP)) if os.path.exists(RP) else None
# track cycling (keirin, Mikhail Yakovlev), from keirin/keirin_data.py, page cycling/
KP = os.path.join(HERE, 'keirin.json')
K = json.load(open(KP)) if os.path.exists(KP) else None
def opt(f): return json.load(open(os.path.join(HERE, f))) if os.path.exists(os.path.join(HERE, f)) else None


M = opt('marathon.json')       # men's marathon, from marathon/marathon_data.py, page marathon/
A = opt('swim.json')           # swimming, from swimming/swim_data.py, page swimming/
# the sports added in December 2026: one page shape for all four, extra() below. key of the texts, color and picture, page, file, name in fixtures
EXTRA = [dict(k=k, sp=sp, path=path, fix=fix, X=opt(f)) for k, sp, path, fix, f in (
    ('bv', 'beach', 'beach-volleyball/', 'beach', 'beach.json'), ('lx', 'lax', 'lacrosse/', 'lacrosse', 'lacrosse.json'),
    ('hj', 'high', 'high-jump/', 'highjump', 'highjump.json'), ('jp', 'horse', 'show-jumping/', 'jumping', 'jumping.json'))]
EXTRA = [x for x in EXTRA if x['X']]
FIX = opt('fixtures.json') or {}  # the coming competitions of each sport, from radar/fixtures.py
N = opt('team.json')           # judo mixed team, from judo/team_data.py, page judo/team/. Counts inside judo
if N:
    D['now'] = dict(D['now'], exp=D['now']['exp'] + N['now']['exp'], one=1 - (1 - D['now']['one']) * (1 - N['now']['one']))
    _t = {t['e']: t['exp'] for t in N['trend']}
    for t in D['trend']: t['exp'], t['one'] = t['exp'] + _t.get(t['e'], 0), 1 - (1 - t['one']) * (1 - _t.get(t['e'], 0))
PRE = {'he': '', 'en': 'en/'}
MEN = ['-60', '-66', '-73', '-81', '-90', '-100', '+100']
WOMEN = ['-48', '-52', '-57', '-63', '-70', '-78', '+78']
CITY_HE = {'Abu Dhabi': 'אבו דאבי', 'Astana': 'אסטנה', 'Baku': 'באקו', 'Benidorm': 'בנידורם', 'Budapest': 'בודפשט',
           'Buenos Aires': 'בואנוס איירס', 'Conegliano': 'קונליאנו', 'Dushanbe': 'דושנבה', 'Guadalajara': 'גוודלחרה',
           'Lausanne': 'לוזאן', 'Lima': 'לימה', 'Linz': 'לינץ', 'Ljubljana': 'לובליאנה', 'Paris': 'פריז', 'Podgorica': 'פודגוריצה',
           'Prague': 'פראג', 'Qingdao': 'צ׳ינגדאו', 'Rome': 'רומא', 'Sarajevo': 'סרייבו', 'Sofia': 'סופיה', 'Tallinn': 'טאלין',
           'Tashkent': 'טשקנט', 'Tbilisi': 'טביליסי', 'Tokyo': 'טוקיו', 'Ulaanbaatar': 'אולן בטור', 'Warsaw': 'ורשה',
           'Zagreb': 'זאגרב', 'Montpellier': 'מונפלייה', 'Cluj-Napoca': 'קלוז׳-נאפוקה', 'Oberwart': 'אוברוורט',
           'Riccione': 'ריצ׳ונה', 'Agadir': 'אגאדיר', 'Almada': 'אלמדה', 'Antalya': 'אנטליה', 'Hohhot': 'הוהוט',
           'Marrakech': 'מרקש', 'Montreal': 'מונטריאול', 'Odivelas': 'אודיבלאש', 'Tel Aviv': 'תל אביב',
           'Ekaterinburg': 'יקטרינבורג', 'Kazan': 'קאזאן', 'Jerusalem': 'ירושלים', 'Doha': 'דוחא', 'Casablanca': 'קזבלנקה', 'Tunis': 'תוניס'}
EV_FMT = {'he': {'Olympic Games': 'אולימפיאדת {c}', 'World Championships': 'אליפות העולם {y}', 'European Championships': 'אליפות אירופה {y}',
                 'Masters': 'מאסטרס {c} {y}', 'Grand Slam': 'גרנד סלאם {c} {y}', 'Grand Prix': 'גרנד פרי {c} {y}',
                 'European Open': 'יורופיאן אופן {c} {y}', 'African Open': 'אפריקן אופן {c} {y}', 'Panamerica Open': 'פאן אמריקן אופן {c} {y}'},
          'en': {'Olympic Games': '{c} Olympics', 'World Championships': 'World Championships {y}', 'European Championships': 'European Championships {y}',
                 'Masters': '{c} Masters {y}', 'Grand Slam': '{c} Grand Slam {y}', 'Grand Prix': '{c} Grand Prix {y}',
                 'European Open': '{c} European Open {y}', 'African Open': '{c} African Open {y}', 'Panamerica Open': '{c} Panamerican Open {y}'}}
ROUND_HE = {'Round of 64': 'שלב ה-64', 'Round of 32': 'שלב ה-32', 'Round of 16': 'שמינית גמר', 'Quarter-Final': 'רבע גמר',
            'Semi-Final': 'חצי גמר', 'Final': 'גמר', 'Bronze': 'קרב על הארד', 'Repechage': 'בית ניחומים',
            'Round 1': 'סיבוב 1', 'Round 2': 'סיבוב 2', 'Round 3': 'סיבוב 3'}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
EVENTS = {e['id']: e for e in D['events']}
ALL_EV = dict(D['all_events']); ALL_EV.update(D['event_names'])
esc = html.escape


def icon(k): return open(os.path.join(HERE, 'art', f'i-{k}.svg')).read().strip()


PHOTOS = opt('photos.json') or {}
OLD = 2023      # a photo from before this year carries its year in the credit
SLUGS = {'Tomer Shuster': 'shuster', 'Anastasia Gorbenko': 'gorbenko', 'Denis Loktev': 'loktev', 'Lea Polonsky': 'polonsky', 'Eitan Ben Shitrit': 'ben-shitrit',
         'Martin Kartavi': 'kartavi', 'Meiron Amir Cheruti': 'cheruti', 'Maru Teferi': 'teferi', 'Haimro Alame': 'alame', 'Gashau Ayale': 'ayale', 'Daniela Munits': 'munits',
         'Elazar and Cuzmiciov': 'elazar', 'Yonatan Kapitolnik': 'kapitolnik'}      # photos of the other sports, by the name in the data     # the judoka with a photo we may publish: who took it, where it is from, its license


def pct(x): return f'{int(x * 100 + 0.5)}%'
def n1(x): return f'{x:.1f}'
def nx(x): return n1(x) if x >= 0.095 else n2(x)      # a sport's medals: 0.9, but 0.05 and not 0.0
def n2(x): return f'{x:.2f}'
def bdi(s): return f'<bdi>{esc(s)}</bdi>'
def ltr(s): return f'<bdi dir="ltr">{s}</bdi>'
def wslug(w): return ('m' if w in MEN else 'w') + w.strip('+-') + ('p' if w[0] == '+' else '')


def pid(full):
    """Name of a page inside the one-page preview: en/j/hershko/ is en-j-hershko."""
    return (full if full.startswith('en/') or full == 'en' else 'he/' + full).strip('/').replace('/', '-')


# IJF country codes (the Olympic ones) to the two-letter names of the flag files in flags/. A code that is not here
# gets no flag, only its letters: neutral athletes (AIN), the IJF and refugee teams (IJF, IRT), and Chinese Taipei
# (TPE), which competes under its own Olympic flag that the open flag set does not have.
ISO = dict(pair.split(':') for pair in (
    'AFG:af ALB:al ALG:dz AND:ad ANG:ao ANT:ag ARG:ar ARM:am ARU:aw ASA:as AUS:au AUT:at AZE:az BAH:bs BAN:bd BAR:bb '
    'BDI:bi BEL:be BEN:bj BER:bm BHU:bt BIH:ba BIZ:bz BLR:by BOL:bo BOT:bw BRA:br BRN:bh BRU:bn BUL:bg BUR:bf CAF:cf '
    'CAM:kh CAN:ca CAY:ky CGO:cg CHA:td CHI:cl CHN:cn CIV:ci CMR:cm COD:cd COK:ck COL:co COM:km CPV:cv CRC:cr CRO:hr '
    'CUB:cu CYP:cy CZE:cz DEN:dk DJI:dj DMA:dm DOM:do ECU:ec EGY:eg ERI:er ESA:sv ESP:es EST:ee ETH:et FIJ:fj FIN:fi '
    'FRA:fr FRO:fo FSM:fm GAB:ga GAM:gm GBR:gb GBS:gw GEO:ge GEQ:gq GER:de GHA:gh GRE:gr GRN:gd GUA:gt GUI:gn GUM:gu '
    'GUY:gy HAI:ht HKG:hk HON:hn HUN:hu INA:id IND:in IRI:ir IRL:ie IRQ:iq ISL:is ISR:il ISV:vi ITA:it IVB:vg JAM:jm '
    'JOR:jo JPN:jp KAZ:kz KEN:ke KGZ:kg KIR:ki KOR:kr KOS:xk KSA:sa KUW:kw LAO:la LAT:lv LBA:ly LBN:lb LBR:lr LCA:lc '
    'LES:ls LIE:li LTU:lt LUX:lu MAC:mo MAD:mg MAR:ma MAS:my MAW:mw MDA:md MDV:mv MEX:mx MGL:mn MHL:mh MKD:mk MLI:ml '
    'MLT:mt MNE:me MON:mc MOZ:mz MRI:mu MTN:mr MYA:mm NAM:na NCA:ni NCL:nc NED:nl NEP:np NGR:ng NIG:ne NOR:no NRU:nr '
    'NZL:nz OMA:om PAK:pk PAN:pa PAR:py PER:pe PHI:ph PLE:ps PLW:pw PNG:pg POL:pl POR:pt PRK:kp PUR:pr PYF:pf QAT:qa '
    'ROU:ro RSA:za RUS:ru RWA:rw SAM:ws SEN:sn SEY:sc SGP:sg SKN:kn SLE:sl SLO:si SMR:sm SOL:sb SOM:so SRB:rs SRI:lk '
    'SSD:ss STP:st SUD:sd SUI:ch SUR:sr SVK:sk SWE:se SWZ:sz SYR:sy TAN:tz TGA:to THA:th TJK:tj TKM:tm TLS:tl TOG:tg '
    'TTO:tt TUN:tn TUR:tr TUV:tv UAE:ae UGA:ug UKR:ua URU:uy USA:us UZB:uz VAN:vu VEN:ve VIE:vn VIN:vc YEM:ye ZAM:zm '
    'ZIM:zw').split())


SPORT_OF = {'floor/': 'floor', 'sailing/': 'sail', 'rhythmic/': 'rg', 'cycling/': 'keirin', 'swimming/': 'swim', 'marathon/': 'run', **{x['path']: x['sp'] for x in EXTRA}}


class Page:
    """One page in one language: knows its own address, so every link it writes is relative."""

    def __init__(self, L, path):
        self.L, self.T, self.path = L, S[L], path
        self.full = PRE[L] + path
        self.up = '../' * self.full.count('/')
        # main or one of the sports: picks the tab, the color and the picture
        self.sport = 'main' if path == '' else SPORT_OF.get(path, 'judo')

    def to(self, full):
        if PREVIEW:
            return '#' + pid(full) if full == '' or full.endswith('/') else full
        return self.up + full or './'

    def href(self, path=''): return self.to(PRE[self.L] + path)

    def flag(self, nat):
        """A small flag in front of a name. Nothing when there is no flag for the code."""
        c = ISO.get(nat)
        return f'<img class="fl" src="{self.to("flags/" + c + ".png")}" alt="" width="20" height="15" loading="lazy">' if c else ''
    def url(self): return BASE + '/' + self.full

    def credit(self, slug, cut=True):
        """Who took the photo, linked to its source page, with the license where there is one. The permissions and licenses all ask for it."""
        x, T = PHOTOS[slug], self.T
        lic = f', <a class="lc" href="{x["licurl"]}">{ltr(x["lic"])}</a>' if x.get('lic') else ''
        return f'<a href="{esc(x["src"])}">{bdi(x["by"][self.L])}</a>{lic}{", " + T["ph_cut"] if cut else ""}'

    def photo(self, slug, name, cap=False):
        """An athlete's photo: beside the name or the number on a phone, across the top of the card on a computer. Nothing when we
        have none. cap puts the name and the year of the photo before the credit, for pages whose title is not the name."""
        if slug not in PHOTOS: return ''
        u = lambda k: self.to(f'photos/{slug}-{k}.jpg')
        return (f'<figure class="ph"><picture><source media="(min-width:1200px)" srcset="{u("wide")}" width="760" height="507">'
                f'<img src="{u("tall")}" alt="{esc(name)}" width="400" height="500"></picture>'
                f'<figcaption>{f"<b>{esc(name)}, {PHOTOS[slug]["year"]}</b> " if cap else ""}{self.T["ph"].format(by=self.credit(slug))}</figcaption></figure>')

    def face(self, slug):
        return (f'<img class="face" src="{self.to(f"photos/{slug}-face.jpg")}" alt="" width="42" height="42" loading="lazy">' if slug in PHOTOS
                else f'<span class="face">{icon(self.sport)}</span>')

    def date(self, s):
        y, m, d = s.split('-')
        return f'{int(d)}.{int(m)}.{y}' if self.L == 'he' else f'{int(d)} {MON[int(m) - 1]} {y}'

    def span(self, e):
        """The days an event ran: 18-20.12.2026. One day, or two months, falls back to the last day."""
        a, z = e.get('start') or e['d'], e['d']
        if a == z or a[:7] != z[:7]:
            return self.date(z)
        return f'{int(a[8:])}-{self.date(z)}'

    def month(self, s):
        y, m, d = s.split('-')
        return f'{int(m)}.{y}' if self.L == 'he' else f'{MON[int(m) - 1]} {y}'

    def ev(self, e):
        city = {'Tallin': 'Tallinn'}.get(e['city'], e['city'])
        f = EV_FMT[self.L].get(e['rank'])
        if not f or not city or (self.L == 'he' and city not in CITY_HE and '{c}' in f):
            return e['name']
        return f.format(c=CITY_HE.get(city, city) if self.L == 'he' else city, y=e['d'][:4])

    def weight(self, w, sex=True):
        t = self.T[('over' if w[0] == '+' else 'upto')].format(n=w[1:])
        if not sex:
            return t
        g = self.T['men' if w in MEN else 'women']
        return f'{g}, {t}' if self.L == 'he' else f'{g} {t}'

    def name(self, j): return j['he'] if self.L == 'he' else j['en']

    def place(self, n):
        if self.L == 'he':
            return self.T['place'].format(n=n)
        return self.T['place'].format(n=f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}")

    def rank(self, j):
        """The official IJF world ranking place. The model's own order is never called a world rank."""
        return self.T['rank'].format(n=j['wrl']) if j['wrl'] else self.T['unranked']

    def round(self, r): return ROUND_HE.get(r, r) if self.L == 'he' else r

    def change(self, a, b, kind='pct'):
        """38% → 30% with an up or down mark. The arrow reads left to right in both languages."""
        f = pct if kind == 'pct' else n2 if kind == 'n2' else (lambda v: str(round(v)))
        d = (round(b * 100) - round(a * 100)) if kind == 'pct' else round((b - a) * 100) if kind == 'n2' else round(b - a)
        mark = f'<span class="ch up">▲</span>' if d > 0 else f'<span class="ch dn">▼</span>' if d < 0 else ''
        return f'<span class="d">{f(a)} → {f(b)}{mark}</span>'

    def share(self, text, item, q, s):
        u = 'https://wa.me/?text=' + quote(text + ' ' + self.url() + '?utm_source=whatsapp&utm_medium=share')
        return (f'<div class="share"><p>{esc(q)}<small>{esc(s)}</small></p>'
                f'<a class="wa" data-item="{item}" href="{u}" target="_blank" rel="noopener">{self.T["share"]}</a></div>')

    def chart(self, cfg): return f'<div class="chart" data-chart="{esc(json.dumps(cfg, ensure_ascii=False))}"></div>'

    def art(self, *sports):
        return '<span class="art">' + ''.join(f'<img src="{self.to("art/" + s + ".svg")}" alt="" width="240" height="180">' for s in sports) + '</span>'

    def nav(self):
        T = self.T
        tab = lambda k, p: f'<a class="t-{k}" href="{self.href(p)}"{" aria-current=page" if self.sport == k else ""}>{icon(k)}{T["nav_" + k]}</a>'
        tabs = tab('main', '') + tab('judo', 'judo/') + (tab('floor', 'floor/') if F else '') + (tab('rg', 'rhythmic/') if G else '') + (tab('sail', 'sailing/') if W else '') + (tab('keirin', 'cycling/') if K else '') + (tab('swim', 'swimming/') if A else '') + (tab('run', 'marathon/') if M else '') + ''.join(tab(x['sp'], x['path']) for x in EXTRA)
        sub = ''
        if self.sport == 'judo':
            here = self.path if self.path == 'judo/team/' else 'e/' if self.path.startswith('e/') else 'how/' if self.path == 'how/' else 'judo/'
            sub = '<nav class="subnav"><div class="wrap">' + ''.join(
                f'<a href="{self.href(p)}"{" aria-current=page" if p == here else ""}>{T[k]}</a>'
                for p, k in (('judo/', 'sub_judo'), *((('judo/team/', 'sub_team'),) if N else ()), ('e/', 'sub_e'), ('how/', 'sub_how'))) + '</div></nav>'
        return f'<nav class="tabs" aria-label="{T["nav_aria"]}"><div class="wrap">{tabs}</div></nav>{sub}'

    def write(self, title, desc, body, image=None):
        L, T = self.L, self.T
        o = 'en' if L == 'he' else 'he'
        img = BASE + '/' + (image or PRE[L] + 'preview.png')
        ga = '' if PREVIEW else (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>\n<script>window.dataLayer=window.dataLayer||[];'
                                 f"function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA}');</script>\n")
        wide = ' wide' if self.sport == 'main' or 'class="dx ' in body else ''          # a dashboard over the full width on a computer
        chrome = f'''<div class="pg s-{self.sport}{wide}"><header class="top"><div class="wrap"><a class="brand" href="{self.href()}"><i></i>{T['brand']}</a><span class="ctx">{T['ctx_home']}</span><a class="dsl" href="https://yonatanback.com/{'he/' if self.L == 'he' else ''}?utm_source=radar&amp;utm_medium=header">{T['ds_link']}</a><a class="lang" href="{self.to(PRE[o] + self.path)}" lang="{o}">{T['other']}</a></div></header>
{self.nav()}
<main><div class="wrap">
{body}
</div></main>
<footer><div class="wrap">{T['footer']}</div></footer></div>'''
        if PREVIEW:
            BUNDLE.append(dict(id=pid(self.full), lang=L, title=title, html=chrome))
            return
        page = f'''<!doctype html>
<html lang="{L}" dir="{'rtl' if L == 'he' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{self.url()}">
<link rel="alternate" hreflang="{L}" href="{self.url()}">
<link rel="alternate" hreflang="{o}" href="{BASE}/{PRE[o]}{self.path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{T['brand']}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{self.url()}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{'he_IL' if L == 'he' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{self.to('favicon.svg')}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800&family=IBM+Plex+Sans+Hebrew:wght@700&family=IBM+Plex+Sans:wght@700&display=swap">
<link rel="stylesheet" href="{self.to('site.css')}?v={VER}">
{ga}<script src="{self.to('site.js')}?v={VER}" defer></script>
</head>
<body>
{chrome}
</body>
</html>
'''
        p = os.path.join(OUT, self.full, 'index.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(page)


def yaxis(lo, hi, step, fmt): 
    t, v = [], lo
    while v <= hi + 1e-9:
        t.append(round(v, 4)); v += step
    return dict(min=lo, max=hi, ticks=t, fmt=fmt)


def fights_table(P, fights):
    T = P.T
    rows = ''.join(f'<tr><td>{P.round(f["rd"])}</td><td>{P.flag(f["nat"])}{bdi(f["opp"])} <small>{f["nat"]}</small></td>'
                   f'<td class="num"><span class="{"w" if f["won"] else "l"}">{T["win"] if f["won"] else T["loss"]}</span> '
                   f'<span class="pts">{f["pts"]:+d}</span></td></tr>' for f in fights)
    return f'<table class="tbl ft"><tr><th>{T["c_round"]}</th><th>{T["c_opp"]}</th><th class="num">{T["pts"]}</th></tr>{rows}</table>'


def judoka_row(P, j):
    T = P.T
    sub = f'{P.weight(j["w"], False)} · {P.rank(j)}'
    extra = '' if j['no1'] else f'<small class="ifx">{T["if_f" if j["sex"] == "W" else "if_m"]}</small>'
    return (f'<a class="row{"" if j["no1"] else " alt"}" href="{P.href("j/" + j["slug"] + "/")}"><span class="who">{P.face(j["slug"])}<span><span class="nm">{esc(P.name(j))}</span>'
            f'<small>{sub}{"" if j["no1"] else "<i class=st title=" + chr(34) + esc(T["if_f" if j["sex"] == "W" else "if_m"]) + chr(34) + ">*</i>"}</small>{extra}</span></span><span class="bar"><i style="width:{min(100, j["medal"] / 0.5 * 100):.1f}%"></i></span>'
            f'<span class="p">{pct(j["medal"])}</span></a>')


def slug_of(q):
    """The photo name of an athlete: judoka carry it, the other sports go by the English name."""
    return q.get('slug') or SLUGS.get(q.get('en'))


def photo_credits(P, people):
    """The photos in a list of athletes: each photographer once, with whose photos they are, each name linked to its own source."""
    by = {}
    for j in people:
        if slug_of(j) in PHOTOS:
            x = PHOTOS[slug_of(j)]
            by.setdefault((x['by'][P.L], x.get('lic')), []).append(j)
    def nm(j, link):       # an old photo says its year
        x = PHOTOS[slug_of(j)]
        return (f'<a href="{esc(x["src"])}">{esc(P.name(j))}</a>' if link else esc(P.name(j))) + (f' {x["year"]}' if x['year'] < OLD else '')
    c = '; '.join(f'{P.credit(slug_of(js[0]), False)} ({", ".join(nm(j, len(js) > 1) for j in js)})' for js in by.values())
    one = len([j for v in by.values() for j in v]) == 1
    return f'<p class="phc">{P.T["ph"].format(by=c) if one else P.T["ph_all"] + " " + c}{", " + P.T["ph_cut"] if one else ". " + P.T["ph_cuts"]}</p>' if c else ''


def event_row(P, e):
    n = len(e['people'])
    return (f'<a href="{P.href("e/" + e["id"] + "/")}"><span class="nm">{esc(P.ev(e))}<small>{P.span(e)}<span class="isn"> · '
            f'{P.T["isr_1"] if n == 1 else P.T["isr_n"].format(n=n)}</span></small></span>{P.change(e["exp0"], e["exp1"], "n2")}</a>')


def banner(P, big, lab, sub, h1, kick, *arts, who=None):
    """The tinted top of each radar: the question, the number and the sport's picture. who = (slug, name): a sport with one
    Israeli in it shows their photo in place of the drawing, when we have one."""
    ph = P.photo(*who, cap=True) if who else ''
    return (f'<div class="ban{" wp" if ph else ""}">{ph}<p class="kick">{kick}</p><h1>{h1}</h1><div class="hero"><div class="num"><div class="big">{big}</div>'
            f'<div class="bigsub"><b>{lab}</b><span>{sub}</span></div></div>{"" if ph else P.art(*arts)}</div></div>')


def with_share(ban, share):
    """A computer shows the share button with the number, inside the tinted box."""
    wa = re.search(r'<a class="wa".*?</a>', share, re.S).group(0)
    return ban[:-len('</div>')] + wa.replace('class="wa"', 'class="wa bw"') + '</div>'


def sport_dash(body):
    """A sport's page as a dashboard on a computer. The parts stay in their phone order; each one that carries a g-… class
    is placed on a three-column grid: the number and the next competitions on one side, a1 over a2 in the middle, b1 over b2
    on the other side, x1, x2… as full rows below, then how it works (closed until pressed) and the way back. A missing
    part gives its place to its neighbour, so every row is filled and the cards line up. With nothing for b1 the two middle parts
    share the rest of the width, one over the other."""
    has = set(re.findall(r'class="g-(\w+)', body))
    body = re.sub(r'<section>(?=<h2>[^<]*</h2><ol class="steps">)', '<section class="hws">', body)
    i = body.index('\n<p class="lede">')
    wa = re.search(r'<a class="wa".*?</a>', body, re.S)
    ban = body[:i][:-len('</div>')] + (wa.group(0).replace('class="wa"', 'class="wa bw"') if wa else '') + '</div>'
    body = ban + body[i:]
    j = body.rindex('<a class="more"')
    body = body[:j] + '<a class="more bk"' + body[j + len('<a class="more"'):]
    nx_ = 'nx' if 'class="card new nx"' in body else 'ban'
    a2 = 'a2' if 'a2' in has else 'a1'
    b1 = 'b1' if 'b1' in has else 'a1'
    b2 = 'b2' if 'b2' in has else b1 if 'b1' in has else a2
    rows = [f'"ban a1 {b1}"', f'"{nx_} {a2} {b2}"'] if 'b1' in has else ['"ban a1 a1"', '"ban a2 a2"', f'"{nx_} a2 a2"']
    rows += [f'"{x} {x} {x}"' for x in sorted(has) if x[0] == 'x']
    if 'class="hws"' in body: rows.append('"hws hws hws"')
    rows.append('"bk bk bk"')
    return f'<div class="dx ds" style="--ga:{esc(" ".join(rows))}">{body}</div>'


def trend_title(T, tr):
    """From 4.2 medals to 3.0: the first value and today's. One number when they read the same."""
    a, b = n1(tr[0][1]), n1(tr[-1][1])
    return T['trend_h'].format(a=a, b=b) if a != b else T['trend_flat'].format(b=b)


def trend_chart(P, tr, label):
    top = max(t[1] for t in tr)
    return P.chart(dict(label=label, x1=max(D['as_of'], tr[-1][0]), y=yaxis(0, max(2.0, -(-top // 0.5) * 0.5), 0.5, 'num1') if top <= 2.5 else yaxis(0, -(-top // 1), 1, 'num1'),
                        s=[dict(p=tr, smooth=True)], ann=[dict(i=0, text=P.month(tr[0][0]), anchor='start', dx=-2)]))


def news(P):
    """What's new on the main radar, newest first: the biggest moves at the last competition of each sport. Results only."""
    T, last = P.T, D['events'][-1]
    noyear = lambda s: esc(re.sub(r' 20\d\d$', '', s))      # the date is on the next line
    items = []
    mv = [p for p in last['people'] if p['slug'] and p['m0'] is not None and p['m1'] is not None and round(p['m0'] * 100) != round(p['m1'] * 100)]
    for p in sorted(mv, key=lambda p: -abs(p['m1'] - p['m0']))[:2]:
        pl = P.place(p['place']) + ', ' if p['place'] else ''
        items.append((last['d'], 'judo', esc(P.name(p)), f'{pl}{noyear(P.ev(last))}<br>{P.date(last["d"])}', P.change(p['m0'], p['m1']), 'j/' + p['slug'] + '/'))
    as_of = D['as_of']
    if F:
        sc = F['scores'][-1]; e = F['events'][sc['e']]
        k = next((i for i, t in enumerate(F['trend']) if t['e'] == sc['e']), None)
        rank = sc['fr'] or sc['qr']
        if k:
            a, z = F['trend'][k - 1]['medal'], F['trend'][k]['medal']
            items.append((sc['d'], 'floor', esc(T['f_name']), f'{P.place(rank) + ", " if rank else ""}{noyear(fev(P, e))}<br>{P.date(sc["d"])}',
                          P.change(a, z) if pct(a) != pct(z) else f'<span class="same"><b class="d">{pct(z)}</b><small>{T["no_change"]}</small></span>', 'floor/'))
    if W:
        # the Israeli whose odds moved most at the last Worlds
        t = W['last']
        s = max(W['sailors'], key=lambda s: abs(s['hist'][-1] - s['hist'][-2]))
        pl = s['res'].get(f'{t["kind"]}{t["y"]}')
        items.append((t['d'], 'sail', esc(P.name(s)), f'{P.place(pl) + ", " if pl else ""}{noyear(fev(P, t))}<br>{P.date(t["d"])}', P.change(*s['hist'][-2:]), 'sailing/'))
    for X, sp, nm, path in ((G, 'rg', T['rg_name'], 'rhythmic/'), (K, 'keirin', T['k_name'], 'cycling/')):
        if not X: continue
        r = (X.get('scores') or X.get('results'))[-1]; e = X['events'][r['e']]        # the last time Israel was there
        k = next((i for i, t in enumerate(X['trend']) if t['e'] == r['e']), None)
        rank = r.get('fr') or r.get('qr') or r.get('place')
        res = P.place(rank) if rank else T['st_' + r['stage']]
        if k: items.append((e['d'], sp, esc(nm), f'{res}, {noyear(fev(P, e))}<br>{P.date(e["d"])}', P.change(X['trend'][k - 1]['medal'], X['trend'][k]['medal']), path))
    for x in EXTRA:
        X = x['X']; a = X.get('news')          # the last competition of the Israelis: who, how it ended, the odds before and after
        if a: items.append((a['d'], x['sp'], esc(T[x['k'] + '_name']), f'{a["res"][P.L]}, {esc(a["label"][P.L])}<br>{P.date(a["d"])}', P.change(a['m0'], a['m1']), x['path']))
    items = sorted(items, key=lambda x: x[0], reverse=True)[:6]
    link = lambda sp, path: f'a class="nw s-{sp}" href="{P.href(path)}"' if path else f'div class="nw s-{sp}"'
    rows = ''.join(f'<{link(sp, path)}><span class="dot">{icon(sp)}</span><span class="n"><b>{a}</b><small>{s}</small></span>{c}</{"a" if path else "div"}>'
                   for _, sp, a, s, c, path in items)
    rows = re.sub(r'<br>([^<]*)</small>', r'<span class="dt"><br>\1</span></small>', rows)          # the date, which a computer shows on the same line
    return f'<section class="card new nws"><h2>{T["new_h"]}</h2>{rows}</section>'


NECK = 0.05            # two sailors closer than this for the same place are both named


def candidates(P, n=6):
    """The athletes most likely to win a medal, all sports in one list."""
    T = P.T
    c = [(j['medal'], 'judo', esc(P.name(j)), f'{T["nav_judo"]}, {P.weight(j["w"], False)}', 'j/' + j['slug'] + '/') for j in D['judoka'] if j['no1']]
    if F:
        c.append((F['me']['medal'], 'floor', esc(T['f_name']), T['sp_floor'], 'floor/'))
    if G: c.append((G['me']['medal'], 'rg', esc(T['rg_name']), T['sp_rg'], 'rhythmic/'))
    if K: c.append((K['me']['medal'], 'keirin', esc(T['k_name']), T['sp_keirin'], 'cycling/'))
    for g in 'WM' if W else '':
        s = [x for x in W['sailors'] if x['g'] == g]
        two = len(s) > 1 and s[0]['medal'] - s[1]['medal'] < NECK
        nm = T['cand_or'].format(a=esc(P.name(s[0])), b=esc(P.name(s[1]))) if two else esc(P.name(s[0]))
        c.append((s[0]['medal'], 'sail', nm, f'{T["sp_sail"]}, {T["women" if g == "W" else "men"].lower()}', 'sailing/'))
    if M: c.append((M['people'][0]['medal'], 'run', esc(P.name(M['people'][0])), T['sp_run'], 'marathon/'))
    for g in (G.get('solo') or []) if G else []: c.append((g['medal'], 'rg', esc(P.name(g)), T['sp_rg'], 'rhythmic/'))
    for x in EXTRA:
        for q in x['X']['people'][:1]: c.append((q['medal'], x['sp'], esc(P.name(q)), T['sp_' + x['sp']], x['path']))
    c.sort(key=lambda x: -x[0])
    rows = ''.join(f'<a class="row cd s-{sp}" href="{P.href(path)}"><span class="who"><span class="dot">{icon(sp)}</span><span><span class="nm">{nm}</span><small>{sub}</small></span></span>'
                   f'<span class="bar"><i style="width:{m / max(0.5, c[0][0]) * 100:.1f}%"></i></span><span class="p">{pct(m)}</span></a>' for m, sp, nm, sub, path in c[:n])
    return (f'<section class="cand"><h2>{T["cand_h"]}</h2><p class="sub">{T["cand_sub"]}</p><div class="rows">{rows}</div>'
            f'<p class="note">{T["cand_note"]}</p></section>')


NEXT_OF = {'judo': ('judo', 'judo/', D), 'floor': ('floor', 'floor/', F), 'rhythmic': ('rg', 'rhythmic/', G), 'windsurfing': ('sail', 'sailing/', W),
           'cycling': ('keirin', 'cycling/', K), 'swimming': ('swim', 'swimming/', A), 'marathon': ('run', 'marathon/', M), **{x['fix']: (x['sp'], x['path'], x['X']) for x in EXTRA}}


def coming(k):
    """The next competitions of a sport. In judo a small Open only counts when Israelis are entered in it."""
    return [e for e in FIX.get(k, []) if e['d'] >= str(date.today()) and (k != 'judo' or e['tier'] != 'CO' or any(j['pid'] in e.get('isr', []) for j in D['judoka']))] if NEXT_OF[k][2] else []


def next_title(P, k, e):
    if k == 'judo': return P.ev(e)
    t = fev(P, e)
    if 'label' in e: return t
    if e['kind'] not in ('wch', 'ech', 'ecu'): return t
    c = FCITY.get(e['city']) if P.L == 'he' else FCITY_EN.get(e['city'], e['city'])
    return f'{t}, {c}' if c else t


def next_when(P, e):
    T, a, z = P.T, e['start'], e['d']; n = (date.fromisoformat(a) - date.today()).days
    days = P.date(z) if a == z else f'{int(a[8:])}-{P.date(z)}' if a[:7] == z[:7] else f'{P.date(a)[:-5]} - {P.date(z)}'
    return f'{ltr(days)} · {T["nx_now"] if n <= 0 else T["nx_1"] if n == 1 else T["nx_in"].format(n=n)}'


def next_who(P, k, e):
    """Who to follow: in judo the Israelis on the entry list once they are on it, otherwise the best medal chances on the radar."""
    T, X = P.T, NEXT_OF[k][2]
    if k in ('floor', 'rhythmic', 'cycling'): return T['nx_who'].format(names=esc(T[{'floor': 'f_name', 'rhythmic': 'rg_name', 'cycling': 'k_name'}[k]]))
    if k == 'judo':
        L = [j for j in D['judoka'] if j['pid'] in e.get('isr', [])]
        if L: return T['nx_ent'].format(names=esc(', '.join(P.name(j) for j in L)))
        if e.get('isr'): return ''        # the list is open and none of the judoka on the radar is on it
        L = [j for j in D['judoka'] if j['no1']][:3]
    elif k == 'windsurfing':
        L = []
        for g in 'WM':
            s = [x for x in X['sailors'] if x['g'] == g]; L += [x for x in s if x['medal'] >= s[0]['medal'] - NECK]
    else: L = X['people'][:3]
    return T['nx_who'].format(names=esc(', '.join(P.name(x) for x in L)))


def next_card(P, rows):
    """The "Next up" box: facts only, which competition, when, and who to follow. Yonatan dropped the "with a win" odds as too speculative."""
    out = ''
    for k, e, link in rows:
        sp, path, _ = NEXT_OF[k]
        who = next_who(P, k, e) if link or e.get('isr') else ''        # a sport's own page lists its people just below
        body = (f'<span class="dot">{icon(sp)}</span><span class="n"><b>{esc(next_title(P, k, e))}</b>'
                f'<small>{"<span class=spn>" + P.T["sp_" + sp] + " · </span>" if link else ""}{next_when(P, e)}{"<span class=fw><br>" + who + "</span>" if who else ""}</small></span>')
        out += f'<a class="nw s-{sp}" href="{P.href(path)}">{body}</a>' if link else f'<div class="nw s-{sp}">{body}</div>'
    return f'<section class="card new nx"><h2>{P.T["nx_h"]}</h2>{out}</section>' if out else ''


def next_up(P):
    """On the main page: the next competition of each sport, the five nearest."""
    L = sorted(((k, coming(k)[0], True) for k in NEXT_OF if coming(k)), key=lambda x: (x[1]['start'], x[1]['d']))
    return next_card(P, L[:5])


def next_sport(P, k): return next_card(P, [(k, e, False) for e in coming(k)[:3]])


GOAL = 8               # medals at Los Angeles, the Olympic Committee's strategic plan (one.co.il/Article/469941.html)


def counts():
    """The chance of exactly 0, 1, 2... medals: every medal chance on the radar is its own coin, thrown together."""
    ps = D['now']['ps'] + ([N['me']['medal']] if N else [])
    if F: ps += [F['me']['medal'], max(0, F['now']['exp'] - F['me']['medal'])]          # Dolgopyat, and the other Israelis on floor together
    if W: ps += [W['w'], W['m']]
    for X in (G, K):
        if X: ps.append(X['me']['medal'])
    if A: ps += A['ps']
    if G: ps += [g['medal'] for g in G.get('solo', [])]
    for x in EXTRA: ps += [q['medal'] for q in x['X']['people']]
    if M: ps += [x['medal'] for x in M['people']]
    c = [1.0]
    for q in ps:
        c = [a * (1 - q) + b * q for a, b in zip(c + [0], [0] + c)]
    return c, sum(ps)


LAST = 7               # the last column of the chart holds this many medals or more


def how_many(P, exp):
    """Columns: how likely each number of medals is. The likeliest one in the main color."""
    T = P.T; c, total = counts()
    if abs(total - exp) > 0.01:
        print(f'!! how many medals: adds up to {total:.3f}, the radar says {exp:.3f}, chart left out'); return ''
    v = c[:LAST] + [sum(c[LAST:])]
    top = max(range(LAST + 1), key=lambda i: v[i])
    cols = ''.join(f'<div class="c{" on" if i == top else ""}"><b>{pct(x)}</b><i style="height:{x / max(v) * 120:.0f}px"></i><span>{i if i < LAST else f"{LAST}+"}</span></div>' for i, x in enumerate(v))
    g = sum(c[GOAL:]); g = T['hm_under'] if g < 0.01 else pct(g)
    h = T['hm_h'].format(n=top) if top not in (1, LAST) else T['hm_h1' if top == 1 else 'hm_h_last'].format(n=LAST)
    return (f'<section class="hm"><h2>{h}</h2><p class="sub">{T["hm_sub"]}</p><div class="cols" role="img" aria-label="{esc(T["hm_sub"])}">{cols}</div>'
            f'<p class="axis">{T["hm_axis"]}</p><p class="gap">{T["hm_goal"].format(p=ltr(g), n=GOAL)}</p></section>')


PAST = opt('past.json')         # today's model, given only the results from before Rio, Tokyo and Paris. Made once, see past/README.md


def past(P, exp):
    """Two columns per Olympics: what the model would have expected and what Israel won. Los Angeles is the live number."""
    T = P.T
    if not PAST: return ''
    rows = [(g, PAST[g]['exp'], PAST[g]['won']) for g in ('2016', '2021', '2024')] + [('2028', exp, None)]
    top = max(max(e, w or 0) for _, e, w in rows)
    PP = opt('past_paris.json')
    info = f'<button type="button" class="ppi" aria-expanded="false" aria-controls="pp" aria-label="{esc(T["pp_i"])}" title="{esc(T["pp_i"])}">i</button>' if PP else ''
    col = lambda v, t, k, x='': f'<div class="{k}"><b>{t}{x}</b><i style="height:{v / top * 170:.0f}px"></i></div>'
    cols = ''.join(f'<div class="g"><div class="b">{col(e, n1(e), "m")}{col(w, w, "won", info if g == "2024" else "") if w is not None else ""}</div><span>{c}<small>{y}</small></span></div>'
                   for (g, e, w), (c, y) in zip(rows, T['past_g']))
    aria = '. '.join(f'{c} {y}: {T["past_m"]} {n1(e)}' + (f', {T["past_w"]} {w}' if w is not None else '') for (g, e, w), (c, y) in zip(rows, T['past_g']))
    pp = ''
    if PP:      # the "i" next to Paris's 7 opens a small floating list: the seven medals and the chance the model gave each
        top_p = max(m['p'] for m in PP['medals'])
        li = ''.join(f'<li><i class="md {m["medal"]}" title="{T["bs_" + m["medal"]]}"></i><b>{m[P.L]}</b><span><i style="width:{m["p"] / .5 * 100:.0f}%"></i></span><em>{pct(m["p"])}</em></li>'
                     for m in sorted(PP['medals'], key=lambda m: -m['p']))
        lg = ''.join(f'<span><i class="md {k}"></i>{T["bs_" + k].lower()}</span>' for k in ('gold', 'silver', 'bronze'))
        pp = (f'<div class="pp" id="pp" role="dialog" aria-label="{esc(T["pp_i"])}" hidden><button type="button" class="ppx" aria-label="{esc(T["pp_x"])}">×</button>'
              f'<h3>{T["pp_t"]}</h3><ul>{li}</ul><p class="lg">{lg}</p></div>')
    return (f'<section class="past"><p class="kick">{T["past_k"]}</p><h2>{T["past_h"]}</h2><p class="sub">{T["past_sub"]}</p>'
            f'<div class="pk"><span><i></i>{T["past_m"]}</span><span class="won"><i></i>{T["past_w"]}</span></div>'
            f'<div class="pc" role="group" aria-label="{esc(aria)}">{cols}</div>{pp}' + ''.join(f'<p class="note">{x}</p>' for x in T['past_n']) + '</section>')


PK_NAME = {'judo': 'nav_judo', 'floor': 'nav_floor', 'sail': 'sp_sail', 'high': 'sp_high', 'beach': 'nav_beach', 'horse': 'sp_horse', 'lax': 'sp_lax', 'keirin': 'sp_keirin'}


def picker(P, tr, exp):
    """The line chart with a breakdown by sport: one row of buttons, the total and every sport with its number today. Each
    one turns its own line on or off, so the total and any sports can be on together. A line starts at the sport's first real value and is never drawn before it."""
    T = P.T
    name = PK_NAME
    zero = lambda v: '0' if v < 0.005 else nx(v)
    out = []
    for X, k in ((D, 'judo'), *OTHERS):
        pts = []
        for i, t in enumerate(X['trend']):
            lab = P.ev(ALL_EV[t['e']]) if k == 'judo' else fev(P, X['events'][t['e']] if 'e' in t and 'label' not in t else t)
            pts.append([t['d'], round(t['exp'], 4), T['after_paris'] if i == 0 and t['d'] < '2024-08-15' else lab])
        now = round(X['now']['exp'], 4)
        if pts[-1][1] != now or pts[-1][0] < D['as_of']: pts.append([D['as_of'], now, T['f_now']])
        few = len(X['trend']) <= 11          # few competitions: straight steps with a dot at each, no curve between them
        a, b, nm = zero(pts[0][1]), zero(now), T['pk_n'].get(k) or T[name.get(k, 'nav_' + k)]
        h = T['pk_one'].format(name=nm, b=b) if len(X['trend']) == 1 else T['pk_h' if a != b else 'pk_flat'].format(name=nm, a=a, b=b)
        out.append(dict(k=k, name=nm, sh=T['nav_' + k] if k != 'sail' else nm, h=h, v=b, now=now, p=pts, few=few, note=T['pk_note'].get(k, '')))
    out.sort(key=lambda x: -x['now'])
    chips = f'<button type="button" class="pk-all" data-k="" aria-pressed="true"><i></i>{T["pk_all"]} <b>{n1(exp)}</b></button>' + ''.join(
        f'<button type="button" class="s-{x["k"]}" data-k="{x["k"]}" aria-pressed="false"><i></i><span class="sn">{x["sh"]}</span><span class="fn">{x["name"]}</span> <b>{x["v"]}</b></button>' for x in out)
    cfg = dict(sports=out, h=T['pk_many'], sub=T['pk_sub'], all=T['pk_all'], both=T['pk_both'], label=T['pk_sub'])
    return (f'<section class="pick" data-pick="{esc(json.dumps(cfg, ensure_ascii=False))}"><h2 aria-live="polite">{trend_title(T, tr)}</h2><p class="sub">{T["trend_sub"]}</p>'
            f'<div class="pkb"><div class="cmp"><button type="button" class="cmpb" aria-expanded="false">{T["pk_cmp"]}</button><span class="tags"></span></div>'
            f'<div class="pkl"><div class="chips" role="group" aria-label="{T["pk_hint"]}">{chips}</div></div>{trend_chart(P, tr, T["trend_label"])}</div><p class="note pn" hidden></p></section>')


JCOL = ['#c2560c', '#7a3fb0', '#b3246b', '#0b7487', '#47566b', '#c03a3a', '#4a46b8', '#5e7212', '#7b4a2d', '#8a6400', '#1d5fb4', '#a03fa0', '#2a8f8f']


def judo_picker(P, tr):
    """The judo line with a breakdown by judoka, built like the main page's breakdown by sport: the total and every judoka
    turn on and off separately. A judoka's line is the chance of a medal after each competition. With the total on, it reads
    as expected medals on the same scale; alone, as a chance in percent. A colour belongs to a judoka, not to a place in the list."""
    T = P.T
    col = {sl: JCOL[i % len(JCOL)] for i, sl in enumerate(sorted(j['slug'] for j in D['judoka']))}
    out = []
    for j in D['judoka']:
        oh, nm = j['odds_hist'], P.name(j)
        pts = [[o['d'], round(o['medal'], 4), T['after_paris'] if o['e'] == '2653' else P.ev(ALL_EV[o['e']])] for o in oh]
        if pts[-1][1] != round(j['medal'], 4) or pts[-1][0] < D['as_of']: pts.append([D['as_of'], round(j['medal'], 4), T['f_now']])
        a, b = pct(oh[0]['medal']), pct(j['medal'])
        out.append(dict(k=j['slug'], name=nm, sh=nm, h=T['jp_h' if a != b else 'jp_flat'].format(name=nm, a=a, b=b), v=b, now=j['medal'], p=pts, few=False,
                        col=col[j['slug']], note='' if j['no1'] else nm + ': ' + T['if_f' if j['sex'] == 'W' else 'if_m'] + '.'))
    chips = f'<button type="button" class="pk-all" data-k="" aria-pressed="true"><i></i>{T["pk_all"]} <b>{nx(D["now"]["exp"])}</b></button>' + ''.join(
        f'<button type="button" data-k="{x["k"]}" style="--blue:{x["col"]}" aria-pressed="false"><i></i><span class="sn">{esc(x["sh"])}</span><span class="fn">{esc(x["name"])}</span> <b>{x["v"]}</b></button>' for x in out)
    cfg = dict(sports=out, h=T['jp_many'], sub=T['jp_sub'], all=T['pk_all'], both=T['jp_both'], label=T['jp_sub'], vf='num2', vf1='pct')
    return (f'<section class="pick tr" data-pick="{esc(json.dumps(cfg, ensure_ascii=False))}"><h2 aria-live="polite">{trend_title(T, tr)}</h2><p class="sub">{T["jd_trend_sub"]}</p>'
            f'<div class="pkb"><div class="cmp"><button type="button" class="cmpb" aria-expanded="false">{T["jp_cmp"]}</button><span class="tags"></span></div>'
            f'<div class="pkl"><div class="chips jn" role="group" aria-label="{T["jp_hint"]}">{chips}</div></div>{trend_chart(P, tr, T["jd_trend_label"])}</div><p class="note pn" hidden></p></section>')


OTHERS = [(X, k) for X, k in ((F, 'floor'), (G, 'rg'), (W, 'sail'), (K, 'keirin'), (A, 'swim'), (M, 'run'), *((x['X'], x['sp']) for x in EXTRA)) if X]


def home(L):
    """The main radar: every sport added up."""
    P = Page(L, ''); T = P.T
    exp, one = D['now']['exp'], D['now']['one']
    ev, day = P.ev(D['last_event']), D['as_of']
    # the line steps at every event of any sport; before its first value a sport counts at that value
    pts = [(t['d'], 'judo', t['exp'], P.ev(ALL_EV[t['e']]) if i else '') for i, t in enumerate(D['trend'])]
    v, tr = {}, []
    for X, k in OTHERS:
        exp, one = exp + X['now']['exp'], 1 - (1 - one) * (1 - X['now']['one'])
        v[k] = X['trend'][0]['exp']
        pts += [(t['d'], k, t['exp'], fev(P, X['events'][t['e']] if 'e' in t and 'label' not in t else t)) for t in X['trend'][1:]]
        e = X.get('last_event')
        if e and e['d'] > day: ev, day = fev(P, e), e['d']
    for d0, k, x, lab in sorted(pts, key=lambda x: x[0]):
        v[k] = x
        tr.append([d0, round(sum(v.values()), 4), lab])
    tr[0][2] = T['after_paris']
    if tr[-1][1] != round(exp, 4):          # the odds of today, when they moved without a competition
        tr.append([D['as_of'], round(exp, 4), T['f_now']])
    fl = ''.join(f'<a class="more s-{k}" href="{P.href(path)}">{T[t]}</a>' for X, k, path, t in (
        (F, 'floor', 'floor/', 'm_how_f'), (G, 'rg', 'rhythmic/', 'm_how_rg'), (W, 'sail', 'sailing/', 'm_how_s'), (K, 'keirin', 'cycling/', 'm_how_keirin'),
        (A, 'swim', 'swimming/', 'm_how_swim'), (M, 'run', 'marathon/', 'm_how_run'), *((x['X'], x['sp'], x['path'], 'm_how_' + x['sp']) for x in EXTRA)) if X)
    # On a computer the parts sit in columns, like a dashboard. On a phone the columns dissolve and the parts follow each
    # other in the order set in site.css (.dash).
    ban = banner(P, n1(exp), T['exp_lab'], T['one_lab'].format(p=pct(one)), T['h1'], T['updated'].format(ev=esc(ev), d=P.date(day)), 'judo', *(k for _, k in OTHERS))
    share = P.share(T['share_home'].format(v=n1(exp), p=pct(one)), 'home', T['share_q'], T['m_share_s'])
    how_ = f'''<section class="howm"><h2>{T['how_h']}</h2><p class="lede">{T['m_how']}</p><p class="note">{T['trend_note']}</p><div class="two"><a class="more s-judo" href="{P.href('how/')}">{T['m_how_j']}</a>{fl}</div></section>'''
    ban = with_share(ban, share)
    names = [('judo', 'how/')] + [(k, path) for X, k, path, t in ((F, 'floor', 'floor/', 0), (G, 'rg', 'rhythmic/', 0), (W, 'sail', 'sailing/', 0), (K, 'keirin', 'cycling/', 0),
             (A, 'swim', 'swimming/', 0), (M, 'run', 'marathon/', 0), *((x['X'], x['sp'], x['path'], 0) for x in EXTRA)) if X]
    foot = (f'<div class="fh"><b>{T["how_h"]}:</b>' + ''.join(f'<a class="more s-{k}" href="{P.href(path)}">{T["pk_n"].get(k) or T[PK_NAME.get(k, "nav_" + k)]}</a>' for k, path in names) + '</div>')
    row = lambda c, *cols: f'<div class="g3 {c}">' + ''.join('<div class="col">' + '\n'.join(x) + '</div>' for x in cols) + '</div>'
    body = ('<div class="dash">' + row('', (ban, sports(P)), (picker(P, tr, exp), f'<div class="duo">{how_many(P, exp)}{past(P, exp)}</div>'), (news(P), candidates(P)))
            + row('one', (next_up(P),)) + row('ph', (how_, share)) + foot + '</div>')
    P.write(T['title_home'], T['desc_home'], body)


def judo(L):
    P = Page(L, 'judo/'); T = P.T
    now, last = D['now'], D['events'][-1]
    tr = [[t['d'], t['exp'], T['after_paris'] if i == 0 else P.ev(ALL_EV[t['e']])] for i, t in enumerate(D['trend'])]
    moved = [p for p in last['people'] if p['m0'] is not None and p['m1'] is not None]
    moved.sort(key=lambda p: -abs(p['m1'] - p['m0']))
    mv = ''
    for p in moved[:5]:
        nm = esc(P.name(p))
        if p['slug']:
            nm = f'<a href="{P.href("j/" + p["slug"] + "/")}">{nm}</a>'
        w, l = sum(f['won'] for f in p['fights']), sum(1 - f['won'] for f in p['fights'])
        pl = P.place(p['place']) + ' · ' if p['place'] else ''
        mv += f'<div class="mv"><span class="n">{nm}<small>{P.weight(p["w"], False)} · {pl}{T["rec"].format(r=ltr(f"{w}-{l}"))}</small></span>{P.change(p["m0"], p["m1"])}</div>'
    steps = ''.join(f'<li><b>{a}</b>{b.format(fights=D["n_fights"] // 1000)}</li>' for a, b in T['steps'])
    wg = ''
    for w in WOMEN + MEN:
        f = D['weights'][w]
        il = [j for j in D['judoka'] if j['w'] == w and j['no1']]
        ilt = f'<small class="il">{esc(P.name(il[0]))} {pct(il[0]["medal"])}</small>' if il else ''
        wg += (f'<a href="{P.href("w/" + wslug(w) + "/")}"><b>{P.weight(w)}</b><small><span class="hide-s">{T["lead"]}: </span>{P.flag(f[0]["nat"])}{bdi(f[0]["name"])}{"" if f[0]["nat"] in ISO else " " + f[0]["nat"]}</small>{ilt}</a>')
    share = P.share(T['jd_share_home'].format(v=n1(now['exp']), p=pct(now['one'])), 'judo', T['share_q'], T['share_s'])
    ban = with_share(banner(P, nx(D['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(D['now']['one'])), T['jd_h1'], T['updated'].format(ev=esc(P.ev(D['last_event'])), d=P.date(D['as_of'])), 'judo'), share)
    # One column on a phone, in this order. On a computer the same parts are placed on a grid, like the main page (.dj in site.css).
    body = f'''<div class="dx dj">{ban}
<p class="lede">{T['jd_lede']}</p>
{next_sport(P, 'judo')}
{judo_picker(P, tr)}
<section class="card mvd"><h2>{T['moved_h'].format(ev=esc(P.ev(last)))}</h2>
<div class="mv"><span class="n"><b>{T['moved_meter']}</b></span>{P.change(last['exp0'], last['exp1'], 'n2')}</div>
{mv}<a class="more" href="{P.href('e/' + last['id'] + '/')}">{T['all_fights']}</a></section>
<section class="lst"><h2>{T['list_h']}</h2><p class="sub">{T['list_sub']}</p>
<div class="rows">{''.join(judoka_row(P, j) for j in D['judoka'])}</div><p class="note">{T['list_note']}</p></section>
{photo_credits(P, D['judoka'])}
{share}
<section class="evd"><h2>{T['events_h']}</h2><p class="sub">{T['events_sub']}</p>
<div class="evs">{''.join(event_row(P, e) for e in D['events'][::-1][:5])}</div><a class="more" href="{P.href('e/')}">{T['all_events']}</a></section>
<section class="wgs"><h2>{T['weights_h']}</h2><p class="sub">{T['weights_sub']}</p><div class="wg">{wg}</div></section>
<section class="hws"><h2>{T['how_h']}</h2><ol class="steps">{steps}</ol><a class="more" href="{P.href('how/')}">{T['how_more']}</a></section></div>'''
    P.write(T['jd_title_home'], T['jd_desc_home'], body, image=PRE[L] + 'judo/preview.png')


FEV = {'he': {'og': 'אולימפיאדת {c}', 'wch': 'אליפות העולם {y}', 'awc': 'גביע העולם {c} {y}', 'wcc': 'גביע האתגר {c} {y}',
              'ech': 'אליפות אירופה {y}', 'ecu': 'גביע אירופה {y}', 'nc': 'גביע האומות {c} {y}', 'asg': 'משחקי אסיה {y}', 'asc': 'אליפות אסיה {y}', 'pac': 'אליפות פאן אמריקה {y}',
              'afc': 'אליפות אפריקה {y}', 'uni': 'אוניברסיאדה {y}', 'sac': 'אליפות דרום אמריקה {y}', 'sag': 'משחקי דרום אמריקה {y}', 'rank': 'עונת השחייה {y}'},
       'en': {'og': '{c} Olympics', 'wch': 'World Championships {y}', 'awc': '{c} World Cup {y}', 'wcc': '{c} Challenge Cup {y}',
              'ech': 'European Championships {y}', 'ecu': 'European Cup {y}', 'nc': '{c} Nations Cup {y}', 'asg': 'Asian Games {y}', 'asc': 'Asian Championships {y}', 'pac': 'Pan American Championships {y}',
              'afc': 'African Championships {y}', 'uni': 'University Games {y}', 'sac': 'South American Championships {y}', 'sag': 'South American Games {y}', 'rank': 'Swimming season {y}'}}
FCITY = {'Cottbus': 'קוטבוס', 'Baku': 'באקו', 'Antalya': 'אנטליה', 'Osijek': 'אוסייק', 'Doha': 'דוחא', 'Cairo': 'קהיר', 'Varna': 'ורנה',
         'Koper': 'קופר', 'Tashkent': 'טשקנט', 'Paris': 'פריז', 'Szombathely': 'סומבטהיי', 'Tel-Aviv': 'תל אביב', 'Mersin': 'מרסין',
         'Sofia': 'סופיה', 'Milan': 'מילאנו', 'Beijing': 'בייג׳ינג', 'Perth': 'פרת׳', 'Hong Kong': 'הונג קונג', 'Nilai': 'ניליי', 'Konya': 'קוניה',
         'Fortaleza': 'פורטלזה', 'Berlin': 'ברלין', 'Milton': 'מילטון', 'Budapest': 'בודפשט', 'Chengdu': 'צ׳נגדו', 'Yerevan': 'ירוואן', 'Pamplona': 'פמפלונה',
         'Burgas': 'בורגס', 'Cluj-Napoca': 'קלוז׳-נאפוקה', 'Gdynia': 'גדיניה', 'Saint-Quentin-en-Yvelines': 'סן-קנטן-אן-איבלין'}
FCITY_EN = {'Tel-Aviv': 'Tel Aviv'}


def fev(P, e):
    """A floor competition's name in the page's language: Cottbus World Cup 2026, גביע העולם קוטבוס 2026."""
    if 'label' in e: return e['label'][P.L]
    f = FEV[P.L].get(e['kind'])
    c = e['city']
    if not f or ('{c}' in f and P.L == 'he' and c not in FCITY):
        return e['title']
    return f.format(c=FCITY.get(c, c) if P.L == 'he' else FCITY_EN.get(c, c), y=e['d'][:4])


def sports(P):
    """The main radar's sport tiles: each sport's expected medals, with a way into that sport."""
    if not F:
        return ''
    T = P.T
    def tile(k, path, name, v, sub):
        return (f'<a class="s-{k}" style="--o:{-round(v * 1000)}" href="{P.href(path)}">{P.art(k)}<b>{name}</b><span class="n">{nx(v)}</span>'
                f'<small><span class="xm">{T["sp_exp"]} · </span>{sub}</small><i>{T["sp_open"]}</i></a>')
    return (f'<section class="spw"><h2>{T["sp_h"]}</h2><div class="sp">'
            + tile('judo', 'judo/', T['sp_judo'], D['now']['exp'], T['sp_judo_sub'].format(n=len(D['judoka'])))
            + tile('floor', 'floor/', T['sp_floor'], F['now']['exp'], T['sp_floor_sub'].format(p=pct(F['me']['medal'])))
            + (tile('rg', 'rhythmic/', T['sp_rg'], G['now']['exp'], T['sp_rg_sub'].format(p=pct(G['me']['medal']))) if G else '')
            + (tile('sail', 'sailing/', T['sp_sail'], W['now']['exp'], T['sp_sail_sub'].format(w=pct(W['w']), m=pct(W['m']))) if W else '')
            + (tile('keirin', 'cycling/', T['sp_keirin'], K['now']['exp'], T['sp_keirin_sub'].format(p=pct(K['me']['medal']))) if K else '')
            + (tile('swim', 'swimming/', T['sp_swim'], A['now']['exp'], T['sp_swim_sub'].format(name=esc(P.name(A['people'][0])), p=pct(A['people'][0]['medal']))) if A else '')
            + (tile('run', 'marathon/', T['sp_run'], M['now']['exp'], T['sp_run_sub'].format(n=len(M['people']))) if M else '')
            + ''.join(tile(x['sp'], x['path'], T['sp_' + x['sp']], x['X']['now']['exp'], T[f'sp_{x["sp"]}_sub'].format(name=esc(P.name(x['X']['people'][0])), p=pct(x['X']['people'][0]['medal']))) for x in EXTRA) + '</div></section>')


def floor(L):
    P = Page(L, 'floor/'); T = P.T
    me = F['me']
    pts = [[t['d'], t['medal'], T['after_paris'] if i == 0 else fev(P, F['events'][t['e']])] for i, t in enumerate(F['trend'])]
    pts.append([F['as_of'], me['medal'], T['f_now']])
    top = max(p[1] for p in pts)
    chart = P.chart(dict(label=T['f_trend_label'], x1=F['as_of'], y=yaxis(0, max(0.5, -(-top // 0.1) * 0.1), 0.1, 'pct'),
                         s=[dict(p=pts, smooth=True)], ann=[dict(i=0, text=P.month(pts[0][0]), anchor='start', dx=-2)]))
    rows = ''
    for b in F['board']:
        mine = b['gid'] == me['gid']
        nm = esc(T['f_name']) if mine else bdi(b['name'].split(' ', 1)[0] + ' ' + b['name'].split(' ', 1)[1].title() if ' ' in b['name'] else b['name'])
        rows += (f'<tr class="{"me" if mine else ""}"><td>{P.flag(b["nat"])}{nm} <small>{b["nat"]}</small></td>'
                 f'<td class="num">{b["score"]:.2f}</td><td class="num">{pct(b["final"])}</td><td class="num">{pct(b["medal"])}</td></tr>')
    board = (f'<table class="tbl"><tr><th>{T["c_gym"]}</th><th class="num">{T["c_score"]}</th><th class="num">{T["c_final"]}</th>'
             f'<th class="num">{T["c_medal"]}</th></tr>{rows}</table>')
    def sc(v, r):
        return '' if v is None else f'{v:.3f}' + (f' <small>({r})</small>' if r else '')
    srows = ''.join(f'<tr><td>{esc(fev(P, F["events"][x["e"]]))}<small class="dt">{P.date(x["d"])}</small></td>'
                    f'<td class="num">{sc(x["q"], x["qr"])}</td><td class="num">{sc(x["f"], x["fr"])}</td></tr>' for x in F['scores'][::-1])
    scores = f'<table class="tbl sc"><tr><th>{T["c_event"]}</th><th class="num">{T["c_q"]}</th><th class="num">{T["c_f"]}</th></tr>{srows}</table>'
    steps = ''.join(f'<li><b>{a}</b>{b}</li>' for a, b in T['f_steps'])
    lim = ''.join(f'<li>{x}</li>' for x in T['f_limits'])
    last = F['last_event']
    body = f'''{banner(P, nx(F['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(F['now']['one'])), T['f_h1'], T['updated'].format(ev=esc(fev(P, last)), d=P.date(last['d'])), 'floor', who=('dolgopyat', T['f_name']))}
<p class="lede">{T['f_lede']}</p>
{next_sport(P, 'floor')}
<section class="g-a1"><h2>{T['f_trend_h']}</h2><p class="sub">{T['f_trend_sub']}</p>{chart}</section>
<section class="g-b1"><h2>{T['f_board_h']}</h2><p class="sub">{T['f_board_sub']}</p>{board}</section>
{P.share(T['f_share'].format(p=pct(me['medal'])), 'floor', T['f_share_q'], T['f_share_s'])}
<section class="g-a2"><h2>{T['f_scores_h']}</h2><p class="sub">{T['f_scores_sub']}</p>{scores}</section>
<section><h2>{T['f_how_h']}</h2><ol class="steps">{steps}</ol><h3>{T['limits_h']}</h3><ul class="lim">{lim}</ul><p class="note">{T['f_src']}</p></section>
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T['f_h1'], T['f_lede'], sport_dash(body), image=PRE[L] + 'floor/preview.png')


NATIONS = {'CHN': ('China', 'סין'), 'BRA': ('Brazil', 'ברזיל'), 'ESP': ('Spain', 'ספרד'), 'BUL': ('Bulgaria', 'בולגריה'), 'ISR': ('Israel', 'ישראל'),
           'UKR': ('Ukraine', 'אוקראינה'), 'GER': ('Germany', 'גרמניה'), 'JPN': ('Japan', 'יפן'), 'ITA': ('Italy', 'איטליה'), 'POL': ('Poland', 'פולין'),
           'BLR': ('Belarus', 'בלארוס'), 'RUS': ('Russia', 'רוסיה'), 'KAZ': ('Kazakhstan', 'קזחסטן'), 'UZB': ('Uzbekistan', 'אוזבקיסטן'), 'FRA': ('France', 'צרפת'),
           'HUN': ('Hungary', 'הונגריה'), 'KOR': ('South Korea', 'דרום קוריאה'), 'MEX': ('Mexico', 'מקסיקו'), 'AZE': ('Azerbaijan', 'אזרבייג׳ן'),
           'GRE': ('Greece', 'יוון'), 'USA': ('United States', 'ארצות הברית'), 'CAN': ('Canada', 'קנדה'), 'EGY': ('Egypt', 'מצרים'), 'AUS': ('Australia', 'אוסטרליה'),
           'FIN': ('Finland', 'פינלנד'), 'EST': ('Estonia', 'אסטוניה'), 'TUR': ('Turkey', 'טורקיה'), 'CZE': ('Czechia', 'צ׳כיה'), 'SRB': ('Serbia', 'סרביה'), 'GEO': ('Georgia', 'גאורגיה'), 'MGL': ('Mongolia', 'מונגוליה'),
           'NED': ('Netherlands', 'הולנד'), 'SUI': ('Switzerland', 'שווייץ'), 'CRO': ('Croatia', 'קרואטיה'), 'UAE': ('UAE', 'איחוד האמירויות'), 'GBR': ('Great Britain', 'בריטניה'),
           'POR': ('Portugal', 'פורטוגל'), 'BEL': ('Belgium', 'בלגיה'), 'AUT': ('Austria', 'אוסטריה'), 'CUB': ('Cuba', 'קובה'), 'KGZ': ('Kyrgyzstan', 'קירגיזסטן')}


def one_event(L, X, k, path, first, who, col, last_h, last_sub, last_table):
    """A radar with one Israeli in one event (the rhythmic group, the keirin): odds, line, rivals, results, method. k is the key of its texts."""
    P = Page(L, path); T = P.T; me = X['me']
    pts = [[t['d'], t['medal'], first if i == 0 else fev(P, X['events'][t['e']])] for i, t in enumerate(X['trend'])] + [[X['as_of'], me['medal'], T['f_now']]]
    top = max(p[1] for p in pts); step = 0.05 if top <= 0.2 else 0.2 if top > 0.5 else 0.1
    chart = P.chart(dict(label=T[k + '_trend_label'], x1=X['as_of'], y=yaxis(0, round(-(-top // step) * step, 2), step, 'pct'),
                         s=[dict(p=pts, smooth=True)], ann=[dict(i=0, text=P.month(pts[0][0]), anchor='start', dx=-2)]))
    rows = ''.join(f'<tr class="{"me" if b["nat"] == "ISR" else ""}"><td>{P.flag(b["nat"])}{who(P, b)}</td><td class="num">{b["w"] or ""}</td>'
                   f'<td class="num">{pct(b["final"])}</td><td class="num">{pct(b["medal"])}</td></tr>' for b in X['board'])
    board = f'<table class="tbl"><tr><th>{col}</th><th class="num">{T["c_worlds"]}</th><th class="num">{T["c_final"]}</th><th class="num">{T["c_medal"]}</th></tr>{rows}</table>'
    steps = ''.join(f'<li><b>{a}</b>{b}</li>' for a, b in T[k + '_steps'])
    lim = ''.join(f'<li>{x}</li>' for x in T[k + '_limits'])
    e = X['last_event']
    body = f'''{banner(P, nx(X['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(X['now']['one'])), T[k + '_h1'], T['updated'].format(ev=esc(fev(P, e)), d=P.date(e['d'])), P.sport, who={'rg': ('rg-group', T['rg_ph']), 'k': ('yakovlev', T['k_name'])}[k])}
<p class="lede">{T[k + '_lede']}</p>
{next_sport(P, path.strip('/'))}
<section class="g-a1"><h2>{T[k + '_trend_h']}</h2><p class="sub">{T[k + '_trend_sub']}</p>{chart}</section>
<section class="g-b1"><h2>{T[k + '_board_h']}</h2><p class="sub">{T[k + '_board_sub']}</p>{board}</section>
{solo(P) if k == 'rg' and X.get('solo') else ''}
{P.share(T[k + '_share'].format(p=pct(me['medal'])), path.strip('/'), T[k + '_share_q'], T[k + '_share_s'])}
<section class="g-a2"><h2>{last_h}</h2><p class="sub">{last_sub}</p>{last_table(P)}</section>
<section><h2>{T['f_how_h']}</h2><ol class="steps">{steps}</ol><h3>{T['limits_h']}</h3><ul class="lim">{lim}</ul><p class="note">{T[k + '_src']}</p></section>
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T[k + '_h1'], T[k + '_lede'], sport_dash(body), image=PRE[L] + path + 'preview.png')


def solo(P):
    """The individual all-around, second event of the rhythmic page."""
    T = P.T; rows = ''.join(f'<tr class="{"me" if b["me"] else ""}"><td>{P.flag(b["nat"])}{esc(P.name(b)) if b["me"] else bdi(b["en"])} <small>{b["nat"]}</small></td><td class="num">{b["w"] or ""}</td>'
                            f'<td class="num">{pct(b["final"])}</td><td class="num">{pct(b["medal"])}</td></tr>' for b in G['solo_board'])
    return (f'<section class="g-x1 solo"><h2>{T["rs_h"]}</h2><p class="sub">{T["rs_sub"]}</p>' + odds_rows(P, [(esc(P.name(g)), T['rs_line'].format(f=pct(g['final']), n=g['w']), g['medal']) for g in G['solo']], 0.2, G['solo'])
            + f'<h3>{T["rs_board_h"]}</h3><p class="sub">{T["rs_board_sub"]}</p><table class="tbl"><tr><th>{T["c_gymf"]}</th><th class="num">{T["c_worlds"]}</th><th class="num">{T["c_final"]}</th><th class="num">{T["c_medal"]}</th></tr>{rows}</table>'
            + f'<p class="note">{T["rs_how"]}</p></section>')


TEAMS = {'United States': 'USA', 'Canada': 'CAN', 'Great Britain': 'GBR', 'Australia': 'AUS', 'Israel': 'ISR', 'Japan': 'JPN', 'Puerto Rico': 'PUR', 'Czech Republic': 'CZE', 'Italy': 'ITA', 'Korea': 'KOR',
         'Germany': 'GER', 'Argentina': 'ARG', 'Philippines': 'PHI', 'New Zealand': 'NZL', 'Netherlands': 'NED', 'Poland': 'POL', 'Latvia': 'LAT', 'France': 'FRA', 'Portugal': 'POR', 'Haudenosaunee': ''}
NATIONS.update({'PUR': ('Puerto Rico', 'פוארטו ריקו'), 'ARG': ('Argentina', 'ארגנטינה'), 'PHI': ('Philippines', 'הפיליפינים'), 'NZL': ('New Zealand', 'ניו זילנד'), 'LAT': ('Latvia', 'לטביה')})


def country(P, name):
    c = TEAMS.get(name, ''); return P.flag(c) + (NATIONS[c][P.L == 'he'] if c in NATIONS else {'Haudenosaunee': ('Haudenosaunee', 'האודנושוני')}.get(name, (name,) * 2)[P.L == 'he'])


def extra(L, x):
    """Beach volleyball, lacrosse, high jump, show jumping: number, who is in the running, line, results, method. The table and the results differ per sport."""
    P = Page(L, x['path']); T = P.T; X, k = x['X'], x['k']; e = X['last_event']
    num = lambda *v: ''.join(f'<td class="num">{a}</td>' for a in v)
    head = lambda *h: '<tr>' + ''.join(f'<th{" class=num" if i else ""}>{t}</th>' for i, t in enumerate(h)) + '</tr>'
    dt = lambda d: f'<small class="dt">{P.date(d)}</small>'
    A_, B_ = '', ''
    if k in ('bv', 'jp'):
        who = lambda b: P.flag(b['nat']) + (esc(b['label'][L]) if b['me'] else bdi(b['name'])) + f' <small>{b["nat"]}</small>'
        third = (lambda b: pct(b['los'])) if k == 'bv' else (lambda b: b['lr'] or '')
        A_ = f'<table class="tbl">{head(T[k + "_c_who"], T[k + "_c_3"], T["c_gold"], T["c_medal"])}' + ''.join(f'<tr class="{"me" if b["me"] else ""}"><td>{who(b)}</td>{num(third(b), pct(b["gold"]), pct(b["medal"]))}</tr>' for b in X['board']) + '</table>'
    if k == 'lx':
        A_ = f'<table class="tbl">{head(T["lx_c_team"], T["bv_c_3"], T["c_gold"], T["c_medal"])}' + ''.join(f'<tr class="{"me" if b["me"] else ""}"><td>{country(P, b["name"])}</td>{num(pct(b["los"]), pct(b["gold"]), pct(b["medal"]))}</tr>' for b in X['board']) + '</table>'
        B_ = f'<table class="tbl sc">{head(T["c_opp_t"], T["lx_c_res"])}' + ''.join(f'<tr><td>{country(P, r["opp"])}<small class="dt">{r["label"][L]}</small></td>{num(ltr(f"{r["us"]}-{r["them"]}"))}</tr>' for r in X['results'][::-1]) + '</table>'
    if k == 'hj':
        A_ = groups_table(T, 'hj', X['groups'], T['hj_none'])
        B_ = f'<table class="tbl sc">{head(T["c_event"], T["hj_c_h"], T["c_place"])}' + ''.join(f'<tr><td>{esc(r["label"][L])}{dt(r["d"])}</td>{num(ltr(f"{r["h"]:.2f}") if r["h"] else "", r["pl"][L])}</tr>' for r in X['results'][::-1]) + '</table>'
    if k == 'bv':
        B_ = f'<table class="tbl sc"><tr><th>{T["c_event"]}</th><th>{T["c_reached"]}</th><th class="num">{T["bv_c_wl"]}</th></tr>' + ''.join(f'<tr><td>{esc(r["label"][L])}{dt(r["d"])}</td><td>{T["bs_" + r["stage"]]}</td>{num(ltr(f"{r["w"]}-{r["l"]}"))}</tr>' for r in X['results'][::-1][:14]) + '</table>'
    if k == 'jp':
        B_ = f'<table class="tbl sc">{head(T["c_event"], T["jp_c_n"], T["c_place"])}' + ''.join(f'<tr><td>{bdi(r["ev"])}{dt(r["d"])}</td>{num(r["n"], r["place"] or "")}</tr>' for r in X['results'][::-1]) + '</table>'
    line = ''
    if len(X['trend']) > 3:
        pts = [[t['d'], t['medal'], t['label'][L]] for t in X['trend']]; top = max(p[1] for p in pts); step = 0.02 if top <= 0.1 else 0.05 if top <= 0.2 else 0.1
        ch = P.chart(dict(label=T[k + '_trend_h'], x1=X['as_of'], y=yaxis(0, round(-(-top // step) * step, 2), step, 'pct'), s=[dict(p=pts, smooth=True)], ann=[dict(i=0, text=P.month(pts[0][0]), anchor='start', dx=-2, **(dict(below=1) if k == 'jp' else {}))]))
        line = f'<section class="g-a1"><h2>{T[k + "_trend_h"]}</h2><p class="sub">{T[k + "_trend_sub"]}</p>{ch}</section>'
    ppl = ''
    if len(X['people']) > 1:
        ppl = f'<section class="g-{"b1" if line else "b1"}"><h2>{T[k + "_who_h"]}</h2><p class="sub">{T[k + "_who_sub"]}</p>' + odds_rows(P, [(esc(P.name(q)), q['sub'][L], q['medal']) for q in X['people']], 0.2, X['people']) + '</section>'
    body = f'''{banner(P, nx(X['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(X['now']['one'])), T[k + '_h1'], T['updated'].format(ev=esc(e['label'][L]), d=P.date(e['d'])), x['sp'], who=(slug_of(X['people'][0]), P.name(X['people'][0])) if len(X['people']) == 1 else None)}
<p class="lede">{T[k + '_lede']}</p>
{next_sport(P, x['fix'])}
{ppl}
<section class="g-{'b2' if line and ppl else 'b1' if line else 'a1'}"><h2>{T[k + '_board_h']}</h2><p class="sub">{T[k + '_board_sub']}</p>{A_}</section>
{line}
{P.share(T[k + '_share'].format(p=pct(X['now']['one'])), x['path'].strip('/'), T[k + '_share_q'], T[k + '_share_s'])}
<section class="g-{'a2' if line or ppl or k == 'hj' else 'b1'}"><h2>{T[k + '_res_h']}</h2><p class="sub">{T[k + '_res_sub']}</p>{B_}</section>
{how_it_works(T, k)}
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T[k + '_h1'], T[k + '_lede'], sport_dash(body), image=PRE[L] + x['path'] + 'preview.png')


def rhythmic(L):
    T = S[L]
    def table(P):
        def sc(v, r): return '' if v is None else f'{v:.2f}' + (f' <small>({r})</small>' if r else '')
        rows = ''.join(f'<tr><td>{esc(fev(P, G["events"][x["e"]]))}<small class="dt">{P.date(x["d"])}</small></td><td class="num">{sc(x["q"], x["qr"])}</td>'
                       f'<td class="num">{sc(x["f"], x["fr"])}</td></tr>' for x in G['scores'][::-1])
        return f'<table class="tbl sc"><tr><th>{T["c_event"]}</th><th class="num">{T["c_q"]}</th><th class="num">{T["c_f"]}</th></tr>{rows}</table>'
    one_event(L, G, 'rg', 'rhythmic/', T['after_paris'], lambda P, b: NATIONS.get(b['nat'], (b['nat'],) * 2)[L == 'he'], T['c_group'], T['rg_scores_h'], T['rg_scores_sub'], table)


def cycling(L):
    T = S[L]
    def who(P, b): return esc(T['k_name']) if b['nat'] == 'ISR' else f'{bdi(b["name"])} <small>{b["nat"]}</small>'
    def table(P):
        rows = ''.join(f'<tr><td>{esc(fev(P, K["events"][x["e"]]))}<small class="dt">{P.date(x["d"])}</small></td><td>{T["st_" + x["stage"]]}</td>'
                       f'<td class="num">{x.get("place", "")}</td></tr>' for x in K['results'][::-1])
        return f'<table class="tbl sc"><tr><th>{T["c_event"]}</th><th>{T["c_reached"]}</th><th class="num">{T["c_place"]}</th></tr>{rows}</table>'
    one_event(L, K, 'k', 'cycling/', T['k_first'], who, T['c_rider'], T['k_res_h'], T['k_res_sub'], table)


def how_it_works(T, key, **kw):
    steps = ''.join(f'<li><b>{a}</b>{b.format(**kw)}</li>' for a, b in T[key + '_steps'])
    return (f'<section><h2>{T["f_how_h"]}</h2><ol class="steps">{steps}</ol><h3>{T["limits_h"]}</h3><ul class="lim">'
            + ''.join(f'<li>{x}</li>' for x in T[key + '_limits']) + f'</ul><p class="note">{T[key + "_src"]}</p></section>')


def odds_rows(P, L, scale, people=()):
    """Name, line under it, chance: rows with a bar. people, in the same order: with a photo of any of them the list gets round
    photos, the sport's sign for the others, and the credits under it."""
    ph = any(slug_of(q) in PHOTOS for q in people)
    who = lambda i, t: f'<span class="who">{P.face(slug_of(people[i]))}<span>{t}</span></span>' if ph else f'<span>{t}</span>'
    return '<div class="rows">' + ''.join(f'<div class="row">{who(i, f"""<span class="nm">{nm}</span><small>{sub}</small>""")}<span class="bar"><i style="width:{m / scale * 100:.1f}%"></i></span>'
                                          f'<span class="p">{pct(m)}</span></div>' for i, (nm, sub, m) in enumerate(L)) + '</div>' + (photo_credits(P, people) if ph else '')


def groups_table(T, k, groups, none=None):
    """How many people in each past group won an Olympic medal."""
    out = ''
    for g in groups:
        t = none if 'lo' not in g else T['s_top'].format(b=g['hi']) if not g['lo'] else T['s_rest'].format(a=g['lo']) if g['hi'] > 99 else T['s_mid'].format(a=g['lo'], b=g['hi'])
        out += (f'<tr><td>{t}</td><td class="num">{g["n"]}</td><td class="num"><span class="mini"><i style="width:{g["medals"] / g["n"] * 100:.0f}%"></i></span>'
                f'{g["medals"]} <small>({pct(g["medals"] / g["n"])})</small></td></tr>')
    return f'<table class="tbl"><tr><th>{T.get(k + "_c_form", T["s_c_form"])}</th><th class="num">{T[k + "_c_n"]}</th><th class="num">{T["s_c_medals"]}</th></tr>{out}</table>'


def marathon(L):
    P = Page(L, 'marathon/'); T = P.T; last = M['last']
    def best(s):       # the best place at a Worlds, or at the Olympics for someone who ran no Worlds
        k = min(s['res'], key=lambda x: (x[:3] != 'wch', s['res'][x]))
        return f'{P.place(s["res"][k])}, {esc(fev(P, dict(kind="wch", d=k[3:], city=""))) if k[:3] == "wch" else T["col_og"] + " " + k[-4:]}'
    who = odds_rows(P, [(esc(P.name(s)), best(s), s['medal']) for s in M['people']], 0.2, M['people'])
    cols = M['cols']
    head = ''.join(f'<th class="num">{T["col_" + k[:-4]]}<br>{k[-4:]}</th>' for k in cols)
    cell = lambda v: f'<b class="md">{v}</b>' if v and v <= 3 else v or ''
    res = ''.join(f'<tr><td>{esc(P.name(s))}</td>' + ''.join(f'<td class="num">{cell(s["res"].get(k))}</td>' for k in cols) + '</tr>' for s in M['people'])
    body = f'''{banner(P, nx(M['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(M['now']['one'])), T['r_h1'], T['updated'].format(ev=esc(fev(P, last)), d=P.date(last['d'])), 'run')}
<p class="lede">{T['r_lede']}</p>
{next_sport(P, 'marathon')}
<section class="g-b1"><h2>{T['r_who_h']}</h2><p class="sub">{T['r_who_sub']}</p>{who}</section>
{P.share(T['r_share'].format(p=pct(M['now']['one'])), 'marathon', T['r_share_q'], T['r_share_s'])}
<section class="g-a2"><h2>{T['r_hist_h']}</h2><p class="sub">{T['r_hist_sub']}</p>{groups_table(T, 'r', M['groups'], T['r_none'])}</section>
<section class="g-a1"><h2>{T['r_res_h']}</h2><p class="sub">{T['r_res_sub']}</p><table class="tbl rs"><tr><th>{T['r_c_s']}</th>{head}</tr>{res}</table></section>
{how_it_works(T, 'r')}
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T['r_h1'], T['r_lede'], sport_dash(body), image=PRE[L] + 'marathon/preview.png')


def swimming(L):
    P = Page(L, 'swimming/'); T = P.T
    ev = lambda e: T['sw_ev'].format(d=e['dist'], s=T['sw_st'][e['stroke']])
    who = odds_rows(P, [(esc(P.name(s)), f'{ev(s["best"])}, {T["sw_rank_y"].format(n=s["best"]["ranks"][str(A["year"])], y=A["year"])}', s['medal']) for s in A['people']], 0.2, A['people'])
    yrs = [str(y) for y in A['years']]
    res = ''.join(f'<tr><td>{esc(P.name(e))}<small class="dt">{ev(e)}</small></td>' + ''.join(f'<td class="num">{e["ranks"].get(y, "")}</td>' for y in yrs) + '</tr>' for e in A['swims'] if yrs[-1] in e['ranks'])
    body = f'''{banner(P, nx(A['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(A['now']['one'])), T['sw_h1'], T['updated_y'].format(d=P.date(A['as_of'])), 'swim')}
<p class="lede">{T['sw_lede']}</p>
{next_sport(P, 'swimming')}
<section class="g-b1"><h2>{T['sw_who_h']}</h2><p class="sub">{T['sw_who_sub']}</p>{who}</section>
<section class="g-a2"><h2>{T['sw_hist_h']}</h2><p class="sub">{T['sw_hist_sub']}</p>{groups_table(T, 'sw', A['groups'])}</section>
{P.share(T['sw_share'].format(p=pct(A['now']['one'])), 'swimming', T['sw_share_q'], T['sw_share_s'])}
<section class="g-a1"><h2>{T['sw_res_h']}</h2><p class="sub">{T['sw_res_sub']}</p><table class="tbl sc"><tr><th>{T['sw_c_s']}</th>{''.join(f'<th class="num">{y}</th>' for y in yrs)}</tr>{res}</table></section>
{how_it_works(T, 'sw')}
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T['sw_h1'], T['sw_lede'], sport_dash(body), image=PRE[L] + 'swimming/preview.png')


def team(L):
    P = Page(L, 'judo/team/'); T = P.T; me = N['me']
    slugs = {j['pid']: j['slug'] for j in D['judoka']}
    def nm(x):
        n = esc((x.get('he') if L == 'he' else None) or x.get('en', ''))
        return f'<a href="{P.href("j/" + slugs[x["pid"]] + "/")}">{n}</a>' if x.get('pid') in slugs else n
    six = ''.join(f'<tr><td>{T["t_" + x["place"]]}</td><td>{nm(x)}</td></tr>' for x in me['six'])
    show = [b for i, b in enumerate(N['board']) if i < 10 or b['nat'] == 'ISR']
    rows = ''.join(f'<tr class="{"me" if b["nat"] == "ISR" else ""}"><td>{P.flag(b["nat"])}{NATIONS.get(b["nat"], (b["nat"],) * 2)[L == "he"]}</td>'
                   f'<td class="num">{pct(b["gold"])}</td><td class="num">{pct(b["medal"])}</td></tr>' for b in show)
    body = f'''{banner(P, nx(N['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(N['now']['one'])), T['t_h1'], T['updated'].format(ev=esc(P.ev(D['last_event'])), d=P.date(D['as_of'])), 'judo')}
<p class="lede">{T['t_lede']}</p>
<section class="g-a1"><h2>{T['t_six_h']}</h2><p class="sub">{T['t_six_sub']}</p><table class="tbl"><tr><th>{T['t_place']}</th><th>{T['c_name']}</th></tr>{six}</table></section>
<section class="g-b1"><h2>{T['t_board_h']}</h2><p class="sub">{T['t_board_sub']}</p><table class="tbl"><tr><th>{T['t_team']}</th><th class="num">{T['c_gold']}</th><th class="num">{T['c_medal']}</th></tr>{rows}</table></section>
{P.share(T['t_share'].format(p=pct(me['medal'])), 'judo-team', T['t_share_q'], T['share_s'])}
{how_it_works(T, 't', n=N['test']['hi_n'], k=N['test']['hi_medals'])}
<a class="more" href="{P.href('judo/')}">{T['back_home']}</a>'''
    P.write(T['t_h1'], T['t_lede'], sport_dash(body), image=PRE[L] + 'judo/preview.png')


def sailing(L):
    P = Page(L, 'sailing/'); T = P.T
    now, last = W['now'], W['last']
    def rows(g):
        out = ''
        for i, s in enumerate(x for x in W['sailors'] if x['g'] == g):
            res = s['res'].get(f'{last["kind"]}{last["y"]}')
            sub = f'<small>{P.place(res)}, {esc(fev(P, last))}</small>' if res else ''
            out += (f'<div class="row"><span><span class="nm">{esc(P.name(s))}</span>{sub}</span><span class="bar"><i style="width:{s["medal"] * 100:.1f}%"></i></span>'
                    f'<span class="p">{pct(s["medal"])}</span></div>')
        return f'<div class="rows">{out}</div>'
    a, b = [s for s in W['sailors'] if s['g'] == 'W'][:2]
    tie = f'<p class="gap">{T["s_tie"].format(a=esc(P.name(a)), b=esc(P.name(b)), p=pct(a["medal"]))}</p>' if a['medal'] - b['medal'] < NECK else ''
    lab = lambda i, t: T['after_paris'] if i == 0 else fev(P, t)
    chart = P.chart(dict(label=T['s_trend_label'], x1=W['as_of'], y=yaxis(0, 0.8 if max(t['w'] for t in W['trend']) <= .8 else 1.0, 0.2, 'pct'),
                         s=[dict(p=[[t['d'], t['w'], lab(i, t)] for i, t in enumerate(W['trend'])], smooth=True),
                            dict(p=[[t['d'], t['m'], lab(i, t)] for i, t in enumerate(W['trend'])], smooth=True, c='ref', name=T['s_m'])],
                         ann=[dict(i=0, text=P.month(W['trend'][0]['d']), anchor='start', dx=-2)] + [dict(i=i, text='') for i in range(1, len(W['trend']) - 1)]))
    key = f'<div class="key"><span><i></i>{T["s_w"]}</span><span><i class="ref"></i>{T["s_m"]}</span></div>'
    hist = ''
    for g in W['groups']:
        t = T['s_top'].format(b=g['hi']) if not g['lo'] else T['s_rest'].format(a=g['lo']) if g['hi'] > 99 else T['s_mid'].format(a=g['lo'], b=g['hi'])
        hist += (f'<tr><td>{t}</td><td class="num">{g["n"]}</td><td class="num"><span class="mini"><i style="width:{g["medals"] / g["n"] * 100:.0f}%"></i></span>'
                 f'{g["medals"]} <small>({pct(g["medals"] / g["n"])})</small></td></tr>')
    cols = W['cols']
    head = ''.join(f'<th class="num">{T["col_" + k[:-4]]}<br>{k[-4:]}</th>' for k in cols)
    def cell(v): return f'<b class="md">{v}</b>' if v and v <= 3 else v or ''
    res = ''.join(f'<tr><td>{esc(P.name(s))}</td>' + ''.join(f'<td class="num">{cell(s["res"].get(k))}</td>' for k in cols) + '</tr>'
                  for g in 'WM' for s in W['sailors'] if s['g'] == g and any(k in s['res'] for k in cols))
    steps = ''.join(f'<li><b>{x}</b>{y.format(n=W["test"]["hi_n"], k=W["test"]["hi_medals"])}</li>' for x, y in T['s_steps'])
    lim = ''.join(f'<li>{x}</li>' for x in T['s_limits'])
    body = f'''{banner(P, nx(W['now']['exp']), T['exp_lab'], T['one_lab'].format(p=pct(W['now']['one'])), T['s_h1'], T['updated'].format(ev=esc(fev(P, last)), d=P.date(last['d'])), 'sail')}
<p class="lede">{T['s_lede']}</p>
{next_sport(P, 'windsurfing')}
<section class="g-b1"><h2>{T['s_w_h']}</h2><p class="sub">{T['s_if_w']}</p>{rows('W')}{tie}</section>
<section class="g-b2"><h2>{T['s_m_h']}</h2><p class="sub">{T['s_if_m']}</p>{rows('M')}</section>
<section class="g-a1"><h2>{T['s_trend_h']}</h2><p class="sub">{T['s_trend_sub']}</p>{key}{chart}</section>
{P.share(T['s_share'].format(v=nx(now['exp']), w=pct(W['w']), m=pct(W['m'])), 'sailing', T['s_share_q'], T['s_share_s'])}
<section class="g-x1"><h2>{T['s_hist_h']}</h2><p class="sub">{T['s_hist_sub']}</p><table class="tbl"><tr><th>{T['s_c_form']}</th><th class="num">{T['s_c_n']}</th><th class="num">{T['s_c_medals']}</th></tr>{hist}</table></section>
<section class="g-a2"><h2>{T['s_res_h']}</h2><p class="sub">{T['s_res_sub']}</p><table class="tbl rs"><tr><th>{T['s_c_s']}</th>{head}</tr>{res}</table></section>
<section><h2>{T['f_how_h']}</h2><ol class="steps">{steps}</ol><h3>{T['limits_h']}</h3><ul class="lim">{lim}</ul><p class="note">{T['s_src']}</p></section>
<a class="more" href="{P.href()}">{T['f_back']}</a>'''
    P.write(T['s_h1'], T['s_lede'], sport_dash(body), image=PRE[L] + 'sailing/preview.png')


def judoka(L, j):
    P = Page(L, f'j/{j["slug"]}/'); T = P.T
    nm = P.name(j); f = j['sex'] == 'W'
    oh = j['odds_hist']
    a, b = oh[0]['medal'], j['medal']
    dd = round(b * 100) - round(a * 100)
    ot = T['j_odds_down' if dd <= -2 else 'j_odds_up' if dd >= 2 else 'j_odds_flat'].format(a=pct(a), b=pct(b))
    pts = [[o['d'], o['medal'], T['after_paris'] if o['e'] == '2653' else P.ev(ALL_EV[o['e']])] for o in oh]
    top = max(p[1] for p in pts)
    step = 0.1 if top <= 0.5 else 0.2
    c1 = P.chart(dict(label=T['j_odds_label'].format(name=nm), x1=D['as_of'], y=yaxis(0, max(0.2, -(-top // step) * step), step, 'pct'),
                      s=[dict(p=pts, smooth=True)]))
    riv = ''
    for i, r in enumerate(j['rivals']):
        h = ltr(f'{r["h2h"][0]}-{r["h2h"][1]}') if r['h2h'] else ''
        riv += (f'<tr class="{"me" if r["me"] else ""}"><td>{P.flag(r["nat"])}{esc(nm) if r["me"] else bdi(r["name"])} <small>{r["nat"]}</small></td>'
                f'<td class="num">{r["wrl"] or ""}</td><td class="num">{r["rating"]}</td><td class="num">{pct(r["medal"])}</td><td class="num">{h}</td></tr>')
    # the last four competitions, fight by fight
    by_e, order = {}, []
    for x in j['fights']:
        if x['e'] not in by_e:
            by_e[x['e']] = []; order.append(x['e'])
        by_e[x['e']].append(dict(rd=x['rd'], opp=en_opp(x['opp']), nat=x['nat'], won=x['won'], pts=x['r1'] - x['r0']))
    place = {p[1]: p[3] for p in j['placings']}
    blocks = ''
    for eid in order[::-1][:4]:
        e = ALL_EV.get(eid)
        title = esc(P.ev(e)) if e else ''
        if eid in EVENTS:
            title = f'<a href="{P.href("e/" + eid + "/")}">{title}</a>'
        meta = P.date(e['d']) + (' · ' + P.place(place[eid]) if eid in place else '')
        me = next((p for p in EVENTS[eid]['people'] if p['pid'] == j['pid']), None) if eid in EVENTS else None
        if me and me['m0'] is not None and me['m1'] is not None:
            meta += f' · {T["e_odds"]} {P.change(me["m0"], me["m1"])}'
        blocks += f'<div class="person"><h3>{title}</h3><p class="meta">{meta}</p>{fights_table(P, by_e[eid])}</div>'
    res = ''.join(f'<tr><td class="num" style="text-align:start">{P.date(ALL_EV[p[1]]["d"] if p[1] in ALL_EV else p[0])}</td><td>'
                  + (f'<a href="{P.href("e/" + p[1] + "/")}">{esc(P.ev(ALL_EV[p[1]]))}</a>' if p[1] in EVENTS else esc(P.ev(ALL_EV[p[1]])) if p[1] in ALL_EV else '')
                  + f'</td><td class="num rpl{" rmd" if p[3] and str(p[3]).isdigit() and int(p[3]) <= 3 else ""}">{p[3]}</td></tr>' for p in j['placings'][:12])
    note = '' if j['no1'] else f'<p class="note keep">{T["if_f" if f else "if_m"]}.</p>'
    # written by the build from the numbers, so it appears and goes away by itself: a note when the official
    # ranking and the model disagree a lot, with the last ten fights as the reason
    last = j['fights'][-10:]
    w10 = sum(x['won'] for x in last)
    if j['wrl'] and j['wrl'] <= 20 and j['frank'] >= j['wrl'] + 5 and len(last) - w10 >= 3:
        note += f'<p class="gap">{T["gap_low"].format(o=j["wrl"], m=j["frank"], l=len(last) - w10, n=len(last))}</p>'
    elif j['wrl'] and j['frank'] <= 12 and j['wrl'] >= j['frank'] + 8 and w10 >= 6:
        note += f'<p class="gap">{T["gap_high"].format(o=j["wrl"], m=j["frank"], w=w10, n=len(last))}</p>'
    if j['no1'] and j.get('go'):
        note += f'<p class="note">{T["j_go"].format(p=pct(j["go"]))}</p>'
    if j.get('age') and abs(j['age_pts']) >= 5:
        note += f'<p class="note">{T["j_age_up" if j["age_pts"] > 0 else "j_age_down"].format(a=j["age"], n=abs(j["age_pts"]))}</p>'
    share = P.share(T['share_j'].format(name=nm, p=pct(j['medal'])), j['slug'], T['share_jq'].format(name=nm), T['share_s'])
    wa = re.search(r'<a class="wa".*?</a>', share, re.S).group(0).replace('class="wa"', 'class="wa bw"')
    nxt = next_card(P, [('judo', e, False) for e in coming('judo')[:3]]).replace('class="card new nx"', 'class="card new nx anx"')
    # One column on a phone, in this order. On a computer the same parts are placed on a grid (.da in site.css); the next competitions show only there.
    body = f'''<div class="dx da{' hp' if j['slug'] in PHOTOS else ''}"><div class="ah">{P.photo(j['slug'], nm)}<p class="kick"><a href="{P.href('w/' + wslug(j['w']) + '/')}">{P.weight(j['w'])}</a> · {P.rank(j)}</p>
<h1>{esc(nm)}</h1>
<div class="jh"><div class="big">{pct(j['medal'])}</div><div class="bigsub"><b>{T['j_medal']}</b><span>{T['j_gold'].format(p=pct(j['gold']))} · {T['j_record'].format(w=j['record'][0], n=j['record'][1])}</span></div></div>
{'' if 'class="gap"' in note else '<p class="lede">' + (T['j_two'].format(o=j['wrl'], m=j['frank']) if j['wrl'] else T['j_two_un'].format(m=j['frank'])) + '</p>'}{note}{wa}</div>
<section class="tr"><h2>{ot}</h2><p class="sub">{T['j_odds_sub'].format(d=P.month(oh[0]['d']))}</p>{c1}</section>
{share}
{nxt}
<section class="riv"><h2>{T['riv_f' if f else 'riv_m']}</h2><p class="sub">{T['riv_sub_f' if f else 'riv_sub']}</p>
<table class="tbl"><tr><th>{T['c_name']}</th><th class="num">{T['c_wrl']}</th><th class="num">{T['c_rating']}</th><th class="num">{T['c_medal']}</th><th class="num">{T['c_h2h']}</th></tr>{riv}</table>
<a class="more" href="{P.href('w/' + wslug(j['w']) + '/')}">{T['full_board']}</a></section>
<section class="fts"><h2>{T['fights_h']}</h2>{blocks}</section>
<section class="res"><h2>{T['res_h']}</h2><table class="tbl"><tr><th>{T['c_date']}</th><th>{T['c_event']}</th><th class="num">{T['c_place']}</th></tr>{res}</table></section>
<a class="more bk" href="{P.href('judo/')}">{T['back_home']}</a></div>'''
    P.write(T['j_title'].format(name=nm), T['j_desc'].format(name=nm, w=P.weight(j['w']), p=pct(j['medal'])), body,
            image=f'{PRE[L]}j/{j["slug"]}/preview.png')


def en_opp(n):
    fam = [x for x in n.split() if x.isupper() and len(x) > 1]
    giv = [x for x in n.split() if x not in fam]
    return ' '.join(giv + ['-'.join(y.title() for y in x.split('-')) for x in fam]) or n


def weight(L, w):
    P = Page(L, f'w/{wslug(w)}/'); T = P.T
    rows = ''
    for i, r in enumerate(D['weights'][w]):
        il = r['nat'] == 'ISR'
        nm = esc(r['he']) if (il and L == 'he' and r['he']) else bdi(r['name'])
        if r['slug']:
            nm = f'<a href="{P.href("j/" + r["slug"] + "/")}">{nm}</a>'
        rows += (f'<tr class="{"me" if il else ""}"><td class="num" style="text-align:start">{i + 1}</td><td>{P.flag(r["nat"])}{nm} <small>{r["nat"]}</small></td>'
                 f'<td class="num">{r["wrl"] or ""}</td><td class="num hide-s">{r["rating"]}</td><td class="num"><span class="mini"><i style="width:{min(100, r["medal"] * 100):.0f}%"></i></span>{pct(r["medal"])}</td>'
                 f'<td class="num">{pct(r["gold"])}</td></tr>')
    il = [j for j in D['judoka'] if j['w'] == w]
    ilh = (f'<div class="rows">{"".join(judoka_row(P, j) for j in il)}</div>{photo_credits(P, il)}' if il else f'<p class="note">{T["w_isr_none"]}</p>')
    nav = ''.join(f'<a href="{P.href("w/" + wslug(x) + "/")}"><b>{P.weight(x)}</b></a>' for x in (WOMEN if w in WOMEN else MEN) if x != w)
    body = f'''
<h1>{T['w_h1'].format(w=P.weight(w))}</h1>
<p class="lede">{T['w_sub']}</p>
{ilh}
<section><table class="tbl"><tr><th></th><th>{T['c_name']}</th><th class="num">{T['c_wrl']}</th><th class="num hide-s">{T['c_rating']}</th><th class="num">{T['c_medal']}</th><th class="num">{T['c_gold']}</th></tr>{rows}</table></section>
<section><h2>{T['weights_h']}</h2><div class="wg">{nav}</div></section>
<a class="more" href="{P.href('judo/')}">{T['back_home']}</a>'''
    P.write(T['w_title'].format(w=P.weight(w)), T['w_sub'], body)


def event(L, e):
    P = Page(L, f'e/{e["id"]}/'); T = P.T
    top = [p for p in e['people'] if p['m0'] is not None or p['m1'] is not None]
    rest = [p for p in e['people'] if p not in top]
    blocks = ''
    for p in top:
        nm = esc(P.name(p))
        if p['slug']:
            nm = f'<a href="{P.href("j/" + p["slug"] + "/")}">{nm}</a>'
        meta = P.weight(p['w']) + (' · ' + P.place(p['place']) if p['place'] else '')
        odds = (f'{T["e_odds"]} {P.change(p["m0"], p["m1"])}' if p['m0'] is not None and p['m1'] is not None
                else f'{T["e_odds"]} <b>{pct(p["m1"] if p["m1"] is not None else p["m0"])}</b>')
        blocks += (f'<div class="person"><h3>{nm}</h3><p class="meta">{meta}</p><p class="meta">{odds} · {T["e_rating"]} {P.change(p["r0"], p["r1"], "int")}</p>'
                   f'{fights_table(P, p["fights"])}</div>')
    rt = ''
    if rest:
        rows = ''.join(f'<tr><td>{esc(p["he"]) if L == "he" and p["he"] != p["en"] else bdi(p["en"])}</td><td>{P.weight(p["w"], False)}</td><td class="num">{p["place"] or ""}</td>'
                       f'<td class="num">{sum(f["won"] for f in p["fights"])}-{sum(1 - f["won"] for f in p["fights"])}</td>'
                       f'<td class="num"><span class="pts">{p["r1"] - p["r0"]:+d}</span></td></tr>' for p in rest)
        note = f'<p class="sub">{T["e_rest_note"]}</p>' if T['e_rest_note'] else ''
        rt = (f'<section><h2>{T["e_rest"]}</h2>{note}<table class="tbl"><tr><th>{T["c_name"]}</th><th></th><th class="num">{T["c_place"]}</th>'
              f'<th class="num">{T["c_rec"]}</th><th class="num">{T["c_pts"]}</th></tr>{rows}</table></section>')
    ids = [x['id'] for x in D['events']]; i = ids.index(e['id'])
    nav = ''.join(event_row(P, D['events'][k]) for k in (i + 1, i - 1) if 0 <= k < len(ids))
    body = f'''<p class="kick">{P.span(e)}</p>
<h1>{esc(P.ev(e))}</h1>
<div class="card" style="margin-top:20px"><div class="mv"><span class="n"><b>{T['e_meter']}</b><small>{T['exp_lab']}</small></span>{P.change(e['exp0'], e['exp1'], 'n2')}</div>
<div class="mv"><span class="n"><small>{T['one_lab'].format(p='').strip()}</small></span>{P.change(e['one0'], e['one1'])}</div></div>
{'<section><h2>' + T['e_top'] + '</h2>' + blocks + '</section>' if top else ''}
{rt}
<section><div class="evs">{nav}</div><a class="more" href="{P.href('e/')}">{T['back_events']}</a></section>'''
    P.write(T['e_title'].format(ev=P.ev(e)), T['desc_home'], body)


def events(L):
    P = Page(L, 'e/'); T = P.T
    body = f'''<h1>{T['events_h1']}</h1><p class="lede">{T['events_lede']}</p>
<div class="evs" style="margin-top:18px">{''.join(event_row(P, e) for e in D['events'][::-1])}</div>
<a class="more" href="{P.href('judo/')}">{T['back_home']}</a>'''
    P.write(T['events_title'], T['events_lede'], body)


def how(L):
    P = Page(L, 'how/'); T = P.T
    j = D['judoka'][0]
    r = next(x for x in j['rivals'] if not x['me'])
    gap = abs(r['rating'] - j['rating'])
    p = 1 / (1 + 10 ** ((r['rating'] - j['rating']) / 400))
    f = dict(fights=D['n_fights'] // 1000, events=D['n_events'], a=esc(P.name(j)), ra=j['rating'], b=bdi(r['name']), rb=r['rating'], gap=gap,
             p=pct(p), g=round(D['k'] * (1 - p)), l=round(D['k'] * p), k=round(j['medal'] * D['sims'] / 1000), pm=pct(j['medal']))
    steps = ''.join(f'<section><h2>{i + 1}. {a}</h2>' + ''.join(f'<p>{x.format(**f)}</p>' for x in ps) + '</section>' for i, (a, ps) in enumerate(T['how']))
    lim = ''.join(f'<li>{x.format(d=P.date(D["as_of"]))}</li>' for x in T['limits'])
    body = f'''<h1>{T['how_h1']}</h1><p class="lede">{T['jd_lede']}</p>
<div class="prose">{steps}<section><h2>{T['limits_h']}</h2><ul>{lim}</ul></section></div>
<a class="more" href="{P.href('judo/')}">{T['back_home']}</a>'''
    P.write(T['how_title'], T['jd_lede'], body)


SHELL = '''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Olympic Radar (draft)</title>
<meta name="claude:search" content="Draft of Olympic Radar, a live forecast site for Israel's judo medals at the Los Angeles 2028 Olympics. Shows expected medals, a trend line since Paris 2024, odds per judoka, weight boards and event recaps, in Hebrew and English. White editorial design with one blue highlight.">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;700;800&family=IBM+Plex+Sans+Hebrew:wght@700&family=IBM+Plex+Sans:wght@700&display=swap">
<link rel="stylesheet" href="site.css">
<script src="site.js"></script>
</head>
<body>
<div id="app"></div>
<script>
/* Draft only: every page of the site lives in pages.json and the #name in the address picks one. */
fetch('pages.json').then(function(r){return r.json()}).then(function(pages){
  var by={};pages.forEach(function(p){by[p.id]=p});
  function show(){var p=by[location.hash.slice(1)]||by.he,h=document.documentElement;
    h.lang=p.lang;h.dir=p.lang==='he'?'rtl':'ltr';document.title=p.title;
    document.getElementById('app').innerHTML=p.html;window.scrollTo(0,0);window.radarDraw()}
  window.addEventListener('hashchange',show);show()});
</script>
</body>
</html>
'''


def main():
    keep = {}
    if os.path.isdir(OUT):      # share images are rendered by og.js after the build; keep the old ones until then
        for root, _, files in os.walk(OUT):
            for fn in files:
                if fn.endswith('.png'):
                    keep[os.path.relpath(os.path.join(root, fn), OUT)] = open(os.path.join(root, fn), 'rb').read()
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for fn in ('site.css', 'site.js', 'favicon.svg'):
        shutil.copy(os.path.join(HERE, fn), OUT)
    for L in ('he', 'en'):
        home(L); judo(L); events(L); how(L)
        if F:
            floor(L)
        if W:
            sailing(L)
        if G:
            rhythmic(L)
        if K:
            cycling(L)
        if N:
            team(L)
        if A:
            swimming(L)
        if M:
            marathon(L)
        for x in EXTRA: extra(L, x)
        for j in D['judoka']:
            judoka(L, j)
        for w in MEN + WOMEN:
            weight(L, w)
        for e in D['events']:
            event(L, e)
    if PREVIEW:
        with open(os.path.join(OUT, 'pages.json'), 'w') as f:
            f.write('[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False) for p in BUNDLE) + '\n]\n')
        open(os.path.join(OUT, 'index.html'), 'w').write(SHELL)
    for rel, b in keep.items():
        os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
        open(os.path.join(OUT, rel), 'wb').write(b)
    shutil.copytree(os.path.join(HERE, 'art'), os.path.join(OUT, 'art'), dirs_exist_ok=True, ignore=shutil.ignore_patterns('i-*'))
    shutil.copytree(os.path.join(HERE, 'photos'), os.path.join(OUT, 'photos'), dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.py'))
    shutil.copytree(os.path.join(HERE, 'flags'), os.path.join(OUT, 'flags'), dirs_exist_ok=True)
    if not PREVIEW:
        urls = sorted(os.path.relpath(r, OUT).replace('.', '').strip('/') for r, _, f in os.walk(OUT) if 'index.html' in f)
        open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join(f'<url><loc>{BASE}/{u + "/" if u else ""}</loc><lastmod>{D["as_of"]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
        open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
        open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print('wrote', n, 'files to', OUT, '(preview)' if PREVIEW else '')


if __name__ == '__main__':
    main()
