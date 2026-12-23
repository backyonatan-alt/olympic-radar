"""Beach volleyball for the radar: writes radar/beach.json. Israel's pair on the men's side is Eylon Elazar and Kevin Cuzmiciov."""
import collections, datetime, json, os, re
from model import D, HERE, load, odds, pairs, run

ME = ('166536', '168348')
TYPES = {'51': 'elite', '52': 'chal', '53': 'fut', '7': 'ech', '4': 'wch', '11': 'nat'}
STAGE = {'pool': ('שלב הבתים', 'group stage'), 'r24': ('סיבוב ראשון', 'first knockout round'), 'r16': ('שמינית גמר', 'round of 16'), 'qf': ('רבע גמר', 'quarter-final'),
         'fourth': ('מקום 4', '4th place'), 'bronze': ('ארד', 'bronze'), 'silver': ('כסף', 'silver'), 'gold': ('זהב', 'gold')}
PEOPLE = dict(he='אלעזר וקוזמיצוב', en='Elazar and Cuzmiciov')
KINDS = {'elite': ('סבב העילית {c}', '{c} Elite'), 'chal': ('צ׳לנג׳ {c}', '{c} Challenge'), 'fut': ('פיוצ׳רס {c}', '{c} Futures'), 'ech': ('אליפות אירופה', 'European Championships'),
         'wch': ('אליפות העולם', 'World Championships'), 'nat': ('גביע האומות האירופי', 'European Nations Cup')}
CITY = {'Warsaw': 'ורשה', 'Yucatan': 'יוקטן', 'Songkhla': 'סונגקלה', 'Nuvali': 'נובאלי', 'Xiamen': 'שיאמן', 'Krakow': 'קרקוב', 'Warmia Mazury': 'ורמיה-מזוריה', 'Baden': 'באדן', 'Hamburg': 'המבורג',
        'João Pessoa': 'ז׳ואאו פסואה', 'Rio de Janeiro': 'ריו דה ז׳ניירו', 'Veracruz': 'ורקרוס', 'Bhubaneswar': 'בהובנשוואר', 'Tlaxcala': 'טלשקלה', 'Nayarit': 'נאיארית', 'Gstaad': 'גשטאד', 'Itapema': 'איטפמה', 'Saquarema': 'סאקוארמה', 'Ostrava': 'אוסטרבה', 'Joao Pessoa': 'ז׳ואאו פסואה', 'Europe': 'באירופה'}


def label(name, kind, d):
    """BPT Challenge Xiamen, 2026: Xiamen Challenge 2026 / צ׳לנג׳ שיאמן 2026. A city we have no Hebrew for stays in Latin letters."""
    if kind not in KINDS: return dict(he=name, en=name)
    c = re.sub(r'^(BPT|Beach)?\s*(Pro Tour)?\s*(Elite16|Elite|Challenge|Futures)\s*|,.*$|\s*20\d\d.*$', '', name).strip(); he, en = KINDS[kind]
    return dict(he=f'{he.format(c=CITY.get(c, c))} {d[:4]}', en=f'{en.format(c=c)} {d[:4]}')


def stage(rows):
    """How far the pair got, from the round and result of its last match."""
    r, won = rows[-1]; r = r.lower()
    if 'final 1st' in r: return 'gold' if won else 'silver'
    if 'final 3rd' in r: return 'bronze' if won else 'fourth'
    if 'quarter' in r: return 'qf'
    if 'round of 16' in r: return 'r16'
    if 'round of' in r: return 'r24'
    return 'pool'


def main():
    R, today = load(), datetime.date.today()
    T, big = collections.OrderedDict(), {}
    for d, a, b, w, r in R:
        if d < D('2024-08-11'): continue
        if r['type'] in ('51', '4', '7') : big[r['tid']] = max(d, big.get(r['tid'], d))
        for p, won in ((a, w), (b, 1 - w)):
            if tuple(sorted(p)) == ME: x = T.setdefault(r['tid'], dict(id=r['tid'], name=r['tname'].strip(), type=r['type'], d=d, w=0, l=0, m=[])); x['d'] = max(d, x['d']); x['w' if won else 'l'] += 1; x['m'].append((r['round'], won))
    days = [D('2024-08-11')] + sorted({x['d'] + datetime.timedelta(days=1) for x in T.values()})
    snap = run(R, keep=days)[4]; trend = []
    for d in days:
        o = odds(pairs(R, snap[d], d)[0], 4000).get(ME, [0, 0, 0]); e = next((x['id'] for x in T.values() if x['d'] + datetime.timedelta(days=1) == d), None)
        x = T.get(e); lab = label(x['name'], TYPES.get(x['type'], 'other'), str(x['d'])) if x else dict(he='אולימפיאדת פריז', en='Paris Olympics')
        trend.append(dict(d=str(d - datetime.timedelta(days=1)), label=lab, e=e, medal=round(o[1], 4), exp=round(o[1], 4)))
    E = run(R)[0]; L, nm = pairs(R, E, today); o = odds(L, 40000)
    if ME not in o or len(L) < 40: raise SystemExit('beach: the Israeli pair or the field is missing, not used')
    order = sorted(o, key=lambda k: -o[k][1]); me = order.index(ME)
    board = [dict(name=re.sub(r',? [A-Z]\.?(?=/|$)', '', nm[k][0]), nat=nm[k][1], me=k == ME, place=i + 1, los=round(o[k][0], 4), medal=round(o[k][1], 4), gold=round(o[k][2], 4)) for i, k in enumerate(order) if i < 12 or k == ME]
    res = [dict(name=x['name'], type=TYPES.get(x['type'], 'other'), d=str(x['d']), w=x['w'], l=x['l'], stage=stage(x['m']), label=label(x['name'], TYPES.get(x['type'], 'other'), str(x['d']))) for x in T.values()]
    for b in board:
        if b['me']: b['label'] = PEOPLE
    med = round(o[ME][1], 4); st = STAGE[res[-1]['stage']]
    json.dump(dict(as_of=str(today), last_event=dict(d=res[-1]['d'], label=res[-1]['label']), people=[dict(PEOPLE, medal=med)],
                   news=dict(d=res[-1]['d'], label=res[-1]['label'], res=dict(he=st[0], en=st[1].capitalize()), m0=trend[-2]['medal'], m1=trend[-1]['medal']), now=dict(exp=round(o[ME][1], 4), one=round(o[ME][1], 4)), me=board[min(me, len(board) - 1)], board=board, trend=trend, results=res, events={x['id']: dict(name=x['name'], type=TYPES.get(x['type'], 'other'), d=str(x['d'])) for x in T.values()},
                   n=len(R)), open(os.path.join(HERE, '..', 'radar', 'beach.json'), 'w'), indent=1, ensure_ascii=False)
    print('beach.json', board[-1] if me > 11 else board[me], [t['medal'] for t in trend])


if __name__ == '__main__': main()
