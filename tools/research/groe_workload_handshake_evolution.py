"""Proposed exact proof-only route succession; retains the historical LI-6 cut."""
from hashlib import sha256

APP_PATH = "cios/applications/flora/web/app.py"
BASE = "4942bb8fdce72bf8c969a53e90c4475e1b7f17b0"
PREDECESSOR = 'd28069b5bf375d4f3cb72b68d439baaf12104f2c34bb7a62fa336f7ccf026757'
SUCCESSOR = '015302ce5ad1ed9304e699251c81e2b747aa32e75adc76596d16182dcc048b97'
INSERTION = b"            if self.path == '/operations/integration/handshake':\n                # Proof-only workload identity receipt; never reaches a tenant,\n                # Source decision, delivery handler or canonical store.\n                from cios.applications.flora.integration_workload_handshake import handshake, MAX_BODY, DENIED\n                lengths=self.headers.get_all('Content-Length') or []\n                valid=(clean_target(self) and self.headers.get('Content-Type','').lower()=='application/json'\n                    and not self.headers.get('Cookie') and not self.headers.get('Origin')\n                    and not self.headers.get('Authorization') and not self.headers.get('Transfer-Encoding')\n                    and len(lengths)==1 and re.fullmatch(r'[0-9]{1,5}',lengths[0])\n                    and 0<int(lengths[0])<=MAX_BODY)\n                self.close_connection=True\n                if not valid:\n                    self._json(DENIED,status=403)\n                    return\n                self.connection.settimeout(10)\n                try:\n                    raw=self.rfile.read(int(lengths[0]))\n                except OSError:\n                    self._json(DENIED,status=403)\n                    return\n                result=handshake(raw,deployed_sha=_public_code_revision()) if len(raw)==int(lengths[0]) else DENIED\n                self._json(result,status=200 if result['status']=='workload_identity_verified' else 403)\n                return\n"
COMPANIONS = {'.github/workflows/groe-li7-dispatch.yml': '867324f6e634496e5ee9e19a869032dc58dcf4786f4cf382819c5ca3ec96d9eb', '.github/workflows/groe-li7-review.yml': '2fd7d368deb2f2d42f948eb2f3f20c2ee6a6e217901762f3bd42dc84197cff17', 'cios/applications/flora/integration_workload_handshake.py': '71b26edfa8b3e15614bab2e6d9a07d0a9f12afe0fe768522fbbdbfc96adf9b83', 'cios/applications/flora/integration_workload_identity.py': '0a431ca2d622daf7a1c161fc83033bf26b75d5b4c531c9618c0b2b6bc45e3413', 'tools/research/groe_factory_identity.py': 'be688b95f80a57b4045e21f2a8ef62c986fada9a8c36c8bbef9dc5859a341a08'}

def predecessor(path, raw):
    from .groe_operational_owner_evolution import native_predecessor
    raw = native_predecessor(path, raw)
    if path != APP_PATH or sha256(raw).hexdigest()!=SUCCESSOR:
        return raw
    assert raw.count(INSERTION)==1
    old=raw.replace(INSERTION,b"",1)
    assert sha256(old).hexdigest()==PREDECESSOR
    return old
