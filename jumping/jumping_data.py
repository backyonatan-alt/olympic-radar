"""Show jumping (individual) for the radar: writes radar/jumping.json."""
import datetime, json, os
from model import D, HERE, field, load, nations, simulate, strength

HEB = json.load(open(os.path.join(HERE, 'names_he.json'), encoding='utf8'))


def odds(C, day, sims):
    s, w, sd, lr = strength(C, day); N, last = nations(C, day); F = field(s, N, last, day); return F, N, simulate(F, s, sd, sims), lr


def main():
    C, today = load(), datetime.date.today(); isr = lambda N, F: [k for k in F if N[k][1] == 'ISR']
    # one point after each quarter: he rides almost every week, and one show moves little
    days = [D('2024-08-07')] + [D(f'{y}-{m:02}-01') for y in range(2024, today.year + 1) for m in (1, 4, 7, 10) if D('2024-08-10') < D(f'{y}-{m:02}-01') <= today] + [today]
    trend = []
    for d in days:
        F, N, o, _ = odds(C, d, 6000); p = [o[k][1] for k in isr(N, F)]; me = [o[k][1] for k in F if N[k][0] == 'Daniel Bluman']
        trend.append(dict(d=str(d), exp=round(sum(p), 4), medal=round(me[0] if me else 0, 4), label=dict(he=f'{d.month}/{d.year}', en=d.strftime('%b %Y'))))
    F, N, o, lrs = odds(C, today, 40000)
    L = sorted(F, key=lambda k: -o[k][1]); I = [k for k in L if N[k][1] == 'ISR']
    if len(F) < 50 or not I: raise SystemExit('jumping: too few riders, not used')
    row = lambda k: dict(name=N[k][0], he=HEB.get(N[k][0], ''), nat=N[k][1], me=N[k][1] == 'ISR', place=L.index(k) + 1, lr=lrs.get(k), final=round(o[k][0], 4), medal=round(o[k][1], 4), gold=round(o[k][2], 4))
    out = [r for i, k in enumerate(L) if i < 12 or k in I for r in [row(k)]]
    blu = I[0]; res = []
    for c in C:
        if blu in c['q'] and c['d'] >= D('2026-01-01') and len(c['q']) >= 20:
            r = c['info'][blu]; res.append(dict(d=str(c['d']), ev=c['ev'], place=c['place'][blu], n=len(c['q']), horse=r['horse'], lr=int(r['lr']) if r['lr'] else None, gp=any(w in c['title'].lower() for w in ('grand prix', 'world cup', 'championship'))))
    p = [o[k][1] for k in I]; one = 1.0
    for x in p: one *= 1 - x
    trend[-1].update(exp=round(sum(p), 4), medal=round(o[blu][1], 4))          # today's point is the number at the top
    ppl = [dict(row(k), en=N[k][0], he=HEB.get(N[k][0]) or N[k][0]) for k in I]
    for q in ppl: q['sub'] = dict(he=f'מקום {q["lr"]} בדירוג העולמי', en=f'No. {q["lr"]} in the world ranking') if q['lr'] else dict(he='', en='')
    for b in out:
        if b['me']: b['label'] = dict(he=b['he'] or b['name'], en=b['name'])
    last = max((c for c in C if blu in c['q']), key=lambda c: c['d'])
    json.dump(dict(as_of=str(today), last_event=dict(d=str(last['d']), label=dict(he=last['ev'], en=last['ev'])), now=dict(exp=round(sum(p), 4), one=round(1 - one, 4)), people=ppl, board=out, trend=trend, results=res, lr=lrs.get(blu),
                   n=sum(len(c['q']) for c in C), classes=len(C), riders=len(F)), open(os.path.join(HERE, '..', 'radar', 'jumping.json'), 'w'), indent=1, ensure_ascii=False)
    print('jumping.json', [(r['name'], r['place'], r['medal']) for r in out], trend, len(res), lrs.get(blu))


if __name__ == '__main__': main()
