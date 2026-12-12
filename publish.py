#!/usr/bin/env python3
"""Publish the Hegel Capital website (www.hegelcap.com, Firebase Hosting site hegel-capital).
Run in Google Cloud Shell, signed in as adrian@hegelcap.com, from this folder:

  python3 publish.py preview   # private preview link (expires after 7 days); the live site is untouched
  python3 publish.py live      # publish to www.hegelcap.com (asks for confirmation)

Publishes the files in site/ with the settings in hosting.json. Firebase keeps every earlier version:
roll back in the Firebase console > hegel-capital > Hosting > Release history.
Uses the Firebase Hosting API directly (the firebase command-line tool fails to sign in inside Cloud Shell).
"""
import gzip, hashlib, json, pathlib, subprocess, sys, urllib.request

SITE, PROJECT = 'hegel-capital', 'hegel-capital'
API = 'https://firebasehosting.googleapis.com/v1beta1'
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'site'

def token():
    return subprocess.check_output(['gcloud', 'auth', 'print-access-token'], text=True).strip()

def call(method, url, tok, body=None, raw=None, ctype='application/json'):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(url, data=data, method=method,
                               headers={'Authorization': f'Bearer {tok}', 'x-goog-user-project': PROJECT, 'Content-Type': ctype})
    try:
        with urllib.request.urlopen(r) as f:
            t = f.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {url}\n{e.code}: {e.read().decode()[:800]}')

def build_version(tok):
    files = {}
    for f in sorted(SRC.rglob('*')):
        if f.is_file() and not f.name.startswith('.'):
            gz = gzip.compress(f.read_bytes(), mtime=0)
            files['/' + f.relative_to(SRC).as_posix()] = (hashlib.sha256(gz).hexdigest(), gz)
    cfg = json.loads((HERE / 'hosting.json').read_text())
    ver = call('POST', f'{API}/sites/{SITE}/versions', tok, {'config': cfg})['name']
    pop = call('POST', f'{API}/{ver}:populateFiles', tok, {'files': {p: h for p, (h, _) in files.items()}})
    need, up = set(pop.get('uploadRequiredHashes', [])), pop.get('uploadUrl')
    by_hash = {h: gz for h, gz in files.values()}
    for h in need:
        call('POST', f'{up}/{h}', tok, raw=by_hash[h], ctype='application/octet-stream')
    call('PATCH', f'{API}/{ver}?update_mask=status', tok, {'status': 'FINALIZED'})
    print(f'{len(files)} files ({len(need)} uploaded), version {ver.rsplit("/", 1)[1]}')
    return ver

def preview():
    tok = token()
    ch = f'{API}/sites/{SITE}/channels'
    got = call('GET', f'{ch}?pageSize=100', tok).get('channels', [])
    if not any(c['name'].endswith('/preview') for c in got):
        call('POST', f'{ch}?channelId=preview', tok, {'ttl': '604800s'})
    ver = build_version(tok)
    call('POST', f'{ch}/preview/releases?versionName={ver}', tok, {'message': 'preview'})
    print('Preview:', call('GET', f'{ch}/preview', tok).get('url'))

def live():
    msg = input('What changed (one line)? ').strip() or 'Website update'
    if input('Publish to www.hegelcap.com? Type yes: ').strip() != 'yes':
        return print('Nothing published.')
    tok = token()
    ver = build_version(tok)
    rel = call('POST', f'{API}/sites/{SITE}/releases?versionName={ver}', tok, {'message': msg})
    print('Live:', rel.get('releaseTime'), '- https://www.hegelcap.com')

if __name__ == '__main__':
    {'preview': preview, 'live': live}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
