import argparse, json
from datetime import date, timedelta
from pathlib import Path

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description='Export local snapshot only; no GLPI writes.')
p.add_argument('--demo-date', type=date.fromisoformat, required=True)
args = p.parse_args()
def load(name):
    return json.loads((root / 'seed' / name).read_text(encoding='utf-8'))
assets, tickets = load('assets.json'), load('tickets.json')
tokens = {a['token'] for a in assets}
if len(tokens) != len(assets) or len({t['key'] for t in tickets}) != len(tickets):
    raise SystemExit('Duplicate asset token or ticket key')
for t in tickets:
    if t['asset_token'] not in tokens or t['status'] not in {'open','closed'}:
        raise SystemExit('Invalid asset link or ticket status: ' + t['key'])
    day = args.demo_date - timedelta(days=t.pop('days_ago'))
    t['date'] = day.isoformat() + 'T' + t.pop('time')
output = root / 'portal' / 'data' / 'snapshot.json'
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps({'assets':assets,'tickets':tickets}, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Wrote {len(assets)} assets and {len(tickets)} tickets to {output}')
