import argparse, json, re
from pathlib import Path
from urllib.parse import urlsplit
import qrcode

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument('--base-url', required=True)
p.add_argument('--token')
args = p.parse_args()
base = args.base_url.rstrip('/')
u = urlsplit(base)
if (u.scheme not in {'http','https'} or not u.hostname or u.hostname in {'localhost','127.0.0.1','0.0.0.0','::1','::'} or u.path or u.query or u.fragment or u.username is not None):
    p.error('Use the portal LAN base URL, e.g. http://192.168.1.42:3000')
assets = json.loads((root / 'seed' / 'assets.json').read_text(encoding='utf-8'))
tokens = [a['token'] for a in assets if not args.token or args.token == a['token']]
if not tokens:
    p.error('No matching asset')
folder = root / 'qr' / 'labels'
folder.mkdir(exist_ok=True)
for token in tokens:
    if not re.fullmatch(r'[A-Za-z0-9_-]+', token):
        p.error('Invalid token')
    link = f'{base}/s/{token}'
    qrcode.make(link).save(str(folder / f'{token}.png'))
    print(f'{token}.png -> {link}')
