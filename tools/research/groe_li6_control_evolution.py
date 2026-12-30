"""Exact bounded LI-6 native control evolution; no historical pin updates."""
from hashlib import sha256

BASE = "ba539318f4cc78c6973e9697f80811382483714a"
CUTS = {
    'cios/applications/flora/web/app.py': (
        'd28069b5bf375d4f3cb72b68d439baaf12104f2c34bb7a62fa336f7ccf026757',
        '359ed2a9141d08b70518807c643fc94e90c5af83883ab6e9d6a9b5d860c2f0e0',
        (
            (b"            if parsed.path in {'/mundara/manage-users', '/mundara/twins', '/mundara/integration-control'}:\n",
             b"            if parsed.path in {'/mundara/manage-users', '/mundara/twins'}:\n"),
            (b"                from cios.applications.flora.mundara_dashboard import render\n                self._html(render(self.headers))\n            elif parsed.path == '/mundara/integration-control':\n                from cios.applications.flora.integration_control import render\n",
             b'                from cios.applications.flora.mundara_dashboard import render\n'),
            (b"        try:\n            # One exact machine operation, with independently pinned signed\n            # envelopes instead of ambient cookies/CSRF or a human session.\n            # All other POST paths continue through the original browser gate.\n            if self.path == '/operations/integration/deliver':\n                from cios.applications.flora.integration_control import submit, MAX_BODY\n                lengths=self.headers.get_all('Content-Length') or []\n                valid=(clean_target(self) and self.headers.get('Content-Type','').lower()=='application/json'\n                    and not self.headers.get('Cookie') and not self.headers.get('Origin')\n                    and not self.headers.get('Authorization') and not self.headers.get('Transfer-Encoding')\n                    and len(lengths)==1 and re.fullmatch(r'[0-9]{1,7}',lengths[0]) and\n                    0<int(lengths[0])<=MAX_BODY and self.storage_status.get('ready') and not pilot_import_mode().conflict)\n                if not valid:\n                    self.close_connection=True\n                    self._json({'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0},status=403)\n                    return\n                self.close_connection=True\n                self.connection.settimeout(10)\n                try:\n                    raw=self.rfile.read(int(lengths[0]))\n                except OSError:\n                    self._json({'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0},status=403)\n                    return\n                result=submit(raw) if len(raw)==int(lengths[0]) else {'status':'hold_or_denied','promoted_groups':0,'canonical_mutations':0}\n                self._json(result,status=403 if result['status']=='hold_or_denied' else 200)\n                return\n",
             b'        try:\n'),
            (b'                save_request(self)\n                return\n            if self.path in {\'/mundara/integration-control/\'+a for a in (\'activate\',\'recurring\',\'pause\',\'resume\',\'revoke\')}:\n                from cios.applications.flora import integration_control\n                from cios.applications.flora.mundara_users import owner\n                owner(self.headers)  # Reject unauthenticated requests before consuming form.\n                _, values = read_form(self, 16384)\n                action=self.path.rsplit(\'/\',1)[1]\n                allowed={\'csrf\',\'policy\',\'plan\'} | ({\'cadence\'} if action==\'recurring\' else set())\n                if set(values)!=allowed or any(len(v)!=1 for v in values.values()):\n                    raise PermissionError("Request verification failed")\n                interval=one(values,\'cadence\') if action==\'recurring\' else None\n                if interval is not None and interval not in {\'1\',\'4\',\'24\'}:\n                    raise PermissionError("Request verification failed")\n                integration_control.owner_action(self.headers,one(values,\'csrf\'),action,one(values,\'policy\'),\n                    one(values,\'plan\'),int(interval) if interval is not None else None)\n                self._redirect(integration_control.PATH)\n',
             b'                save_request(self)\n'),
        ),
    ),
    'cios/applications/flora/mundara_warm.py': (
        'e7bfeee31e2956620cc30a79a28e29391ba5a0ac22ca6fe32995ebf9b9390780',
        '2363f515575ded178368eec5388ca413a8be49006d57b0b6d9e94452980de220',
        (
            (b'        body += \'<p><a href="/mundara/manage-users">Manage Users</a></p><p><a href="/mundara/integration-control">Intelligence Integration</a></p>\'\n',
             b'        body += \'<p><a href="/mundara/manage-users">Manage Users</a></p>\'\n'),
        ),
    ),
}

def predecessor(path, current):
    # Exact additive proof-only successor; the predecessor LI-6 pin and
    # all historical bytes, cuts and comparison requirements remain intact.
    from .groe_workload_handshake_evolution import predecessor as handshake_predecessor
    current=handshake_predecessor(path,current)
    cut = CUTS.get(path)
    if cut is None or sha256(current).hexdigest() != cut[0]:
        return current
    prior = current
    for successor, ancestor in cut[2]:
        assert prior.count(successor) == 1
        prior = prior.replace(successor, ancestor, 1)
    assert sha256(prior).hexdigest() == cut[1]
    return prior
