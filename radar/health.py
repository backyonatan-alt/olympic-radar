"""Which sources are failing, and since when: radar/health.json. Empty when all is well.
  health.py fail|ok <source>     noted by update.sh after each sport
  health.py check                fails when a source has been down for three days or more, so that GitHub sends an email"""
import datetime, json, os, sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'health.json')
H = json.load(open(P)) if os.path.exists(P) else {}
today = datetime.date.today()
if sys.argv[1] == 'check':
    old = {k: d for k, d in H.items() if (today - datetime.date.fromisoformat(d)).days >= 3}
    print('failing sources:', H or 'none')
    sys.exit(f'down for three days or more, the site shows their last good numbers: {old}' if old else 0)
if sys.argv[1] == 'fail': H.setdefault(sys.argv[2], str(today))
else: H.pop(sys.argv[2], None)
json.dump(H, open(P, 'w'), indent=1)
