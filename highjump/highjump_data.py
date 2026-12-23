"""Men's high jump for the radar: writes radar/highjump.json. New Worlds go into results.csv, his other meets into meets.csv."""
import csv, datetime, json, math, os
from model import HERE, curve, form, key, load, prob, starters, test

ME, STEPS = 'Yonathan Kapitolnik', [('2024-08-10', 2024, 'אולימפיאדת פריז', 'Paris Olympics'), ('2025-09-16', 2025, 'אליפות העולם 2025', '2025 World Championships')]


def main():
    R = load(); S = starters(R, 2028 - STEPS[-1][1]); trend = []
    for d, y, he, en in STEPS:
        p = round(prob(curve(starters(R, 2028 - y)), form(R, key(ME), y)[0]), 4); trend.append(dict(d=d, medal=p, exp=p, label=dict(he=he, en=en)))
    P, b, f = test(R, 2028 - STEPS[-1][1]); m = trend[-1]['medal']; old = [s for s in S if s[2]]; new = [s for s in S if not s[2]]
    cuts = [0, 8, 16, 999]
    groups = [dict(lo=a, hi=z, n=len(q), medals=sum(q)) for a, z in zip(cuts, cuts[1:]) for q in [[s[3] for s in old if a <= math.exp(s[1]) < z]]] + [dict(n=len(new), medals=sum(s[3] for s in new))]
    res = [dict(d=r['date'], h=float(r['height']) if r['height'] else None, place=int(r['place_he']) if r['place_he'].isdigit() else None, label=dict(he=r['he'], en=r['en']), pl=dict(he=r['place_he'], en=r['place_en'])) for r in csv.DictReader(open(os.path.join(HERE, 'meets.csv'), encoding='utf8'))]
    out = dict(as_of=str(datetime.date.today()), last_event=dict(d=res[-1]['d'], label=res[-1]['label']), now=dict(exp=m, one=m), people=[dict(he='יונתן קפיטולניק', en='Yonatan Kapitolnik', medal=m)], trend=trend, groups=groups, results=res,
               form=round(math.exp(form(R, key(ME), STEPS[-1][1])[0]), 1), test=dict(n=len(P), brier=round(b, 4), flat=round(f, 4)))
    json.dump(out, open(os.path.join(HERE, '..', 'radar', 'highjump.json'), 'w'), indent=1, ensure_ascii=False); print('highjump.json', trend, groups, out['form'], out['test'])


if __name__ == '__main__': main()
