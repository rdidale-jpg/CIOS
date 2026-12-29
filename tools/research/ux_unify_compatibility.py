"""Preserve historical validation through the pinned Facts-first changes."""
from hashlib import sha256
from pathlib import Path
import subprocess

BASE = "b2c7f168b4ff7b42a4518cf9ab9fed0aeda22618"
PINS = {
    "cios/applications/flora/visual_panels.py": "6e6c554da2776a265f5dc53191f600052eb4885a10c3c9220f0a3a817e949500",
    "cios/applications/flora/visual_streams.py": "5c1017baea87839598ef0d30e23dbf4f212319f43005d8170fa2bced766f56b2",
    "cios/applications/flora/public_routes.py": "0f6a7ce86ef1e8520c48924040134e970f7fd849f93d25422d40148eb9b763e5",
    "cios/applications/flora/intelligence_presentation.py": "540853ddd3478bedeca2ab828f68aa8ca0988cbbdf2d37431a72c4740147a07c",
}


INTEGRATION_BASE = "ad5345f7379e3b22b4a2ef012b7036170726e8d0"
INTEGRATION = {
    "cios/applications/flora/visual_panels.py": "d2b99753e31743950732aeefabb5c89cab43a67231991406eec27e35721f69a6",
    "cios/applications/flora/visual_streams.py": "9ae610b518047ab7155bf5c71a775d76d5b42908bfab55dab7e6555a94a80228",
    "cios/applications/flora/public_routes.py": "01abad3081e90c828227d7b664a67169a9b261fd98d8eb21a87f53947461a989",
    "cios/applications/flora/web/app.py": "bec05ce0f6ee8e1a6096e4fa645b136762a6141db1b3e7f410e887c8dadbd925",
}

BANKING_BASE="12f2aaef2e988222d4c0d79dbcc454ba3603a014"
BANKING={
    "cios/applications/flora/visual_panels.py": "04d1fe6a45004606c111cb72eefce11f56022b20b4d1d7a32d58e08f87dd06b7",
    "cios/applications/flora/visual_streams.py": "a968e8b5849e78789efa1fa0c6b517f241ef08071660f3d357ac7c4951c4682d",
}

EXPERIENCE_BASE = "c56bd74f130c4d855baf522ba8ba99fe87317fb1"
EXPERIENCE = {
    "cios/applications/flora/visual_panels.py": "561425f9d27ce417f427657961905e265e1a6a34c90542f5b4194c0de2c23ef0",
    "cios/applications/flora/visual_streams.py": "a6e2bd6aaacd2ab32d4b47f61822c756defa8655cfb30c6ffd85b63464e099ea",
}


COHORT_BASE = "9a1e69fed6e1cf25c99476351232d69e9307a610"
COHORT = {
    "cios/applications/flora/visual_panels.py": "ac2b26a81307d3ffe6420e3032dd64fcba9587b7219f5f4a39d7c8c65809cf03",
    "cios/applications/flora/visual_streams.py": "27b74b09e2619d476404739a419379b9945798b1ab55014f02fa778d5a5ec17c",
}


LVIR_BASE = "2757e459f90fc4e1156180acf5f7ed9a40c292d9"
LVIR = {
    "cios/applications/flora/visual_panels.py": "c35485b91557d25124ad7a7e2c3b3b268d0e3c11dd3aeadb68df63b63e22429f",
    "cios/applications/flora/visual_streams.py": "69299c919ecbedd26b50d2f0d1b0ea42ec74e3cf164065ab7e06a17ed1a2f7fe",
}


# Route continuity changes one exact public dispatch branch. Historical owner
# checks still receive their original bytes after matching the entire new file.
AVIATION_JOURNEY_BASE = "088275e75365f1f251537d21e2601f10aa8e861a"
AVIATION_JOURNEY_APP = "cios/applications/flora/web/app.py"
AVIATION_JOURNEY_SHA256 = "547a14898b829af23e711ff4d97a332dc7f10bfbb5bd9f88b7dd3560f40ca446"


# Exact draft Factory presentation hook. Security dispatch and the earlier
# owner files are still checked against their independently pinned versions.
FACTORY_PREVIEW_BASE = "3e5aa2fc5dc1531ffb305374c91fad831b998fad"
FACTORY_PREVIEW_APP = "2c2d58493e6ff23ed8864cd6c0c71aa9377400a7aa3b7994efcbf4bb61c59385"


# Finite optional Lloyds preview routes. Match entire files before exposing
# their exact predecessor to historical checks; no unknown evolution is accepted.
PREVIEW_ROUTE_BASE = '97d316c640c96d99c2301819f8aac00b3b9c1398'
PREVIEW_ROUTE_PINS = {'cios/applications/flora/web/app.py': '232d7d9fbf736adc1d1c9735038a53cb0508af5e8c18b29ee46582fc0d47ec69', 'cios/applications/flora/public_routes.py': '17a39084779442cdea73a0bd9922be6722c815ac0ee3dfa2b164810472575916'}


# Gold Standard: one optional finite route and stylesheet. Historical pins stay
# immutable; only the entire reviewed bytes may resolve to #730's predecessor.
GOLD_ROUTE_BASE = 'eaca26f2b31c3c9227bb797d60f7d3492a8313d1'
GOLD_ROUTE_PINS = {'cios/applications/flora/web/app.py': '4cd79245a09eb776effa62e1276b33abaada8980c4cd87b485f1bc6de1e45990', 'cios/applications/flora/public_routes.py': 'ec4fc4eabb697ce7d1eec8f69e9dc361179faed37dbc145d517c233ac35a94e9'}

def gold_route_predecessor(root, path, current):
    if path in GOLD_ROUTE_PINS and sha256(current).hexdigest() == GOLD_ROUTE_PINS[path]:
        return subprocess.check_output(['git', 'show', f'{GOLD_ROUTE_BASE}:{path}'], cwd=root)
    return current


# CEO default: exact reviewed evolution; every earlier pin remains immutable.
CEO_BASE = '1c13e6962516dbb071b2133f2c1a3de87647e2ac'
CEO_PINS = {'cios/applications/flora/web/app.py': '4bfa58b674ffc293300626632d894894e9543e862386bebc92646ad835b05b2c', 'cios/applications/flora/public_routes.py': 'a9da56cb647eeecf1e8e3b0aae0454c577fdb670a220d84a79b53fbbb5c21662', 'cios/applications/flora/visual_streams.py': '5dc89b7988f0a45e4fbcad94c015a0d0e9735fbddaa513f53c42aeacf171270f', 'cios/applications/flora/research_intelligence/source_import.py': '4ec4d32e8ff09d3e5de187bcab2969618e5d4084a9a4da0cc0804fabcd54e6fa', 'tools/research/history_integrity.py': 'cd7715aa1065f6384fd2f342377e6b465dd3e29e631a806082a3f29a839ef323'}

def ceo_predecessor(root,path,current):
    # The dated editorial review has its own exact cut. Keep the entire
    # original Gold comparison below, including rejection of unknown edits.
    if (path == 'cios/applications/flora/leadership_agenda.py'
            and sha256(current).hexdigest() == 'bac13cce7bc2a7a23edc3c14e94714929ffb7e15a21e792151c7ee4d4f864f3d'):
        current = subprocess.check_output(
            ['git', 'show', '274d4f43b35feda77a75d7bca37983926d7e5bb7:' + path], cwd=root)
        assert sha256(current).hexdigest() == '0f3bd5cd2a7f01635188baf8075c06cf21a4cd6ca883490aa34927845c284b61'
    if (path == 'tools/research/history_integrity.py'
            and sha256(current).hexdigest() == '3c9a966871e4e156e25957123ceb35d6da6bf5c2a557c565e8b1cd8561dd2558'):
        current = subprocess.check_output(
            ['git', 'show', '6d283a3025e6594e2ba50422c1707cd19faf9b92:' + path], cwd=root)
    # Explicit owner-authorised ordinary-facts evolution. Match the entire
    # reviewed cut and retain every private function, import and module constant.
    # Historical pins and the failure/skip comparator remain unchanged.
    factual_cuts = {'cios/applications/flora/research_intelligence/source_import.py': ('768893a6798a77c682bea54ccea0fdeeda3d8263d3a6e44417e7345cdf3bd7a1', ('_factual_url', '_ordinary_factual_method', 'current_source_records', 'document_use_allowed', 'minimal_factual_integrity', 'public_factual_record', 'public_statement_record', 'routine_factual_use')), 'cios/applications/flora/financial_intelligence/candidate_analytics.py': ('444fc32ddbb62a504d902ffe506d1eba0e6d518460545aa9a5bb9d4ee998eccc', ('Derivation', 'Measurement', 'Reconciliation', 'calculate', 'public_factual_projection', 'reconcile')), 'cios/applications/flora/financial_intelligence/public_statements.py': ('563fb7f528c883fd470a41e0f4c2110b74dc7e9b7e854eb52eed8ad8bcbbe623', ('Line', 'economic_projection', 'project')), 'tools/research/history_integrity.py': ('6b710d19d2e09fec84992fffb2e25180e3332b3164817ba6fb05f358d48dd877', ('verify_history',))}
    cut = factual_cuts.get(path)
    if cut and sha256(current).hexdigest() == cut[0]:
        previous = subprocess.check_output(['git','show','8be67e3d49ad17886c1cc14da3c646271b21017e:'+path],cwd=root)
        import ast
        def protected(raw):
            tree = ast.parse(raw)
            tree.body = [n for n in tree.body if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) or n.name not in cut[1]]
            return ast.dump(tree, include_attributes=False)
        assert protected(current) == protected(previous), 'Unlisted public-facts owner change: '+path
        current = previous

    # Bounded CEO research additions: match the complete checker, then retain
    # the prior checker for historical tests. Unknown mutations are untouched.
    if (path == 'tools/research/history_integrity.py'
            and sha256(current).hexdigest() == '14f1b43ef217717cd6807e35c580d2c8519da2f636750a6d44ad576528b48cf7'):
        previous = subprocess.check_output(['git', 'show', '201fe851a531ecb854d3ba8e3416bc667ab8c860:'+path], cwd=root)
        import ast
        def retained(raw):
            tree = ast.parse(raw)
            tree.body = [n for n in tree.body if not isinstance(n, ast.FunctionDef) or n.name != 'verify_history']
            return ast.dump(tree, include_attributes=False)
        assert retained(current) == retained(previous), 'Unlisted history checker change'
        current = previous
    # Exact Gold v2 disclosure-withdrawal and temporal-composition changes.
    # Only these reviewed full bytes may resolve to their predecessor; every
    # unknown edit continues through the unchanged historical checks.
    gold_v2 = {'cios/applications/flora/intelligence_presentation.py': 'e5f82d7e1abea575ea6e50441f507f32720a32bb97a89254ad25c155ec78e8b4', 'cios/applications/flora/leadership_agenda.py': '0f3bd5cd2a7f01635188baf8075c06cf21a4cd6ca883490aa34927845c284b61', 'cios/applications/flora/research_intelligence/views.py': '28997a53be2c405280091b00e87aaf79bee2512653ef69821301b791b529c5e5'}
    if path in gold_v2 and sha256(current).hexdigest()==gold_v2[path]:
        current=subprocess.check_output(['git','show','1c8c8ae17bb2af3c95bf264d7df9befb60b0b576:'+path],cwd=root)
    if (path == 'tools/research/history_integrity.py'
            and sha256(current).hexdigest() == '0997765ee681eb84fe0113ce6dc31f0a64b39447b6a0b4c946290063ff43e451'):
        current = subprocess.check_output(['git','show','1c8c8ae17bb2af3c95bf264d7df9befb60b0b576:'+path],cwd=root)
    # This exact history-checker evolution admits only the two additive FCA
    # product files. Historical checks still receive their original checker;
    # an unrecognised change is never projected back to an approved cut.
    if (path == 'tools/research/history_integrity.py'
            and sha256(current).hexdigest() == '210b4e636268b0132529af7a6963ad3034c6986791b115c68c3344950d3db0c6'):
        current = subprocess.check_output(['git', 'show', '6b10935a31079d27fe00c88bf241d3d6bf1e3c98:'+path], cwd=root)
    if path in CEO_PINS and sha256(current).hexdigest()==CEO_PINS[path]:
        return subprocess.check_output(['git','show',CEO_BASE+':'+path],cwd=root)
    return current


# The finite Mundara GET/HEAD routes extend the normal Flora dispatcher.
MUNDARA_PUBLIC_BASE = '577898fe787d8ff88435670cd4a16ca8acda34dc'
MUNDARA_PUBLIC_PINS = {'cios/applications/flora/web/app.py': '79a5650e4b31681cf1043e5e3a06fb44d52e93439bb7cf3a63d308e929817fad', 'cios/applications/flora/public_routes.py': '355a8ff01cfac7a667170ace6b190299677a92bb259b9e1d94731996f9f97453'}


MUNDARA_EXPERIENCE_BASE = '2994721816c13bd59660f66b654d950eb246877c'
MUNDARA_EXPERIENCE_PINS = {'cios/applications/flora/web/app.py': 'c7d3a9ce1e43a975f273dafb564d3f927faeebb070ad1c2583fe736f5025b3af', 'cios/applications/flora/public_routes.py': 'fea614570d178d0d2872b0ac2530eae934bc09ed927beefb5b5048e1b91274cc'}


MUNDARA_COMPONENT_BASE = 'd37e314e7f0055366c5d97c28e7eecf05864c697'
MUNDARA_COMPONENT_PINS = {'cios/applications/flora/web/app.py': '675a7ad4e5917e92a67bc5faa33510d4eb8a43fd9c2242c6d8e9e80a6b734ce5', 'cios/applications/flora/public_routes.py': 'd961e928e5008e05e7dc6dc7438051ccbe04ed5aada180199792c2b7b9a17e2f'}


MUNDARA_WARM_BASE = '210e2bcbcb664760bbc4aaf055609c2903ee8b16'
MUNDARA_WARM_PINS = {'cios/applications/flora/web/app.py': '5a09976107a16d12ea0c6f429dfbb193d6d5ce77601f3d084a21e7c1b06d1eb9', 'cios/applications/flora/public_routes.py': 'ff6a4fc125d2c51fec54821b427542d53b80eb1562d0e1fecf664bdaef031aea'}


def mundara_public_predecessor(root, path, current):
    if sha256(current).hexdigest() == MUNDARA_WARM_PINS.get(path):
        current = subprocess.check_output(['git', 'show', f'{MUNDARA_WARM_BASE}:{path}'], cwd=root)
    if sha256(current).hexdigest() == MUNDARA_COMPONENT_PINS.get(path):
        current = subprocess.check_output(['git', 'show', f'{MUNDARA_COMPONENT_BASE}:{path}'], cwd=root)
    if sha256(current).hexdigest() == MUNDARA_EXPERIENCE_PINS.get(path):
        current = subprocess.check_output(['git', 'show', f'{MUNDARA_EXPERIENCE_BASE}:{path}'], cwd=root)
    if sha256(current).hexdigest() == MUNDARA_PUBLIC_PINS.get(path):
        return subprocess.check_output(['git', 'show', f'{MUNDARA_PUBLIC_BASE}:{path}'], cwd=root)
    return current


# Colleague Alpha extends these owners. Only the exact candidate bytes can
# be projected back to the live predecessor for historical owner checks.
ALPHA_BASE = "3bdfc3750f3c29a51d11a4c15204ce274d113bc1"
ALPHA_PINS = {
    "cios/applications/flora/commercial_mission.py": "c1ceb098b84b2a1880f8d682b14c48aa26096810a5a78cd68c2f0e55b17029f3",
    "cios/applications/flora/security_web.py": "4fe5b2a2d4900c0c26d9b203fb5261021d388c31741c7ea683aa920bdf573ed7",
    "cios/applications/flora/security_store.py": "3402705785578187364b4db38830fbd70a6aee18ac5144437539c64667317b3c",
    "cios/applications/flora/web/app.py": "8287c9f1fe92b69d05c6aa7423dc8c8732e875fc59f4875893daca8f386d897b",
}


DEFAULT_EMAIL_BASE = "8c6ef93e0c56f4d3d877da37b9b1fdf7e6097643"
DEFAULT_EMAIL_PINS = {
    "cios/applications/flora/security_store.py": "a50055e6aa2304ba6c96cbceb5ac785eb7aeef7e7df7af2a6de080366b429f05",
    "cios/applications/flora/security_web.py": "cb5fb8e4ecff1a91491eccd0aa0cfe0a58c0f705cce3b09a0f34055c21530dac",
}


# Replay the reviewed native Twin routes and protected Growth releases in reverse
# history order. Only exact committed bytes are recognised. Keep the original
# UXR-1 and RUD-1 cuts and the AUTH-2 function-level checks intact.
# Current Welcome candidate, compared byte-for-byte to the committed cut.
# Runtime auth and profile checks still execute on the shipping candidate.
WELCOME_BASE = '8001bc53d840760269ff4662aac6aa7593f060b6'
WELCOME_CUT = '813b3ad0ad0c45e574629534b77a164f72800ccb'
WELCOME_OWNERS = {
    'cios/applications/flora/commercial_mission.py',
    'cios/applications/flora/public_routes.py',
    'cios/applications/flora/security_web.py',
    'cios/applications/flora/web/app.py',
}


MUNDARA_PRODUCT_CUTS = (
    ('cios/applications/flora/supabase_identity.py',
     'd01d26667105f33a6c043544c4570471c9728e21', '8c6ef93e0c56f4d3d877da37b9b1fdf7e6097643'),
    ('cios/applications/flora/supabase_identity.py',
     '9e961e360420afc1cc8f07a215edf73c5bf82d04', '3bdfc3750f3c29a51d11a4c15204ce274d113bc1'),
    ('cios/applications/flora/web/app.py',
     '8ed829e6796e564096977886cd28619fd66cc96c', '60e33b924276b8765059fc872d35bfe0ab117572'),
    ('cios/applications/flora/web/app.py',
     '8bb9b0197125daa33ebad64d880b1b0511220c3d', 'f4fd31251575701131be58883107e794105e2d31'),
    ('cios/applications/flora/web/app.py',
     'edcb70ee48d41b50feab600c4d165dba3eb991bd', '2ccc4ac997c96c33869089fc2f7ea51b85ace939'),
    ('cios/applications/flora/easyjet_capabilities.py',
     'ce26b2d9c3367019dacfac46f95f6ef43662a399', 'ca38412452e75d95d0a5b942487421c735b4943f'),
    ('cios/applications/flora/public_routes.py',
     'f209fa62befa98cba6a8958b9709641cf3ffee49', '93b5a9a164a70212f5a2e6f9b4ed783d32748cf5'),
)


# E1 preserves the deployed #778 owner cut. Only the exact request,
# browser-auth presentation and provider coalescing routines may differ.
E1_BASE = 'b2fa0140aa75e0206dea954dd6311ba472bf5238'
E1_CUTS = {
    'cios/applications/flora/security_store.py': (
        '4087420bb4dc56b1193cd74d091780f722a39b4720cedc03a289db436e857114',
        {'page_provider_verification', 'end_page_provider_verification'}, 'SecurityStore', {'_token'},
    ),
    'cios/applications/flora/security_web.py': (
        '52133565fee4b610fda82887ff34de96a69437f29cc52a30cdb7d12fbd5ee906',
        {'auth_get', 'auth_post'}, None, set(),
    ),
    'cios/applications/flora/web/app.py': (
        'aa162dc41072ebd6bd7cbcab9d0ce28e8985debfda285634cf15bb7410d27014',
        set(), 'FloraWebHandler', {'do_GET', '_dispatch_get', 'do_POST', '_mundara_art', '_body', '_redirect'},
    ),
}


def e1_predecessor(root, path, current):
    import ast

    cut = E1_CUTS.get(path)
    if cut is None or sha256(current).hexdigest() != cut[0]:
        return current
    previous = subprocess.check_output(['git', 'show', f'{E1_BASE}:{path}'], cwd=root)

    def retained(raw):
        tree = ast.parse(raw)
        tree.body = [node for node in tree.body if not (
            isinstance(node, ast.FunctionDef) and node.name in cut[1]
            or path.endswith('/security_store.py') and isinstance(node, ast.Assign)
            and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == '_PAGE_VERIFICATIONS'
        )]
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == cut[2]:
                node.body = [item for item in node.body
                             if not isinstance(item, ast.FunctionDef) or item.name not in cut[3]]
        return ast.dump(tree, include_attributes=False)

    assert retained(current) == retained(previous), 'Unexpected change outside the E1 boundary'
    return previous


# P6.4: exact additive Atlas route and consent-bound dispatch evolution.
# Historical comparators still receive byte-identical main predecessors.
# Unknown edits are never projected back. Current route, access, CSRF,
# Source withdrawal and isolation tests exercise the actual candidate.
ATLAS_BASE = '2dc76cccd4a31fdfb2d0e275078da0396328a1df'
ATLAS_CUTS = {
    'cios/applications/flora/web/app.py': (
        'e3ce594b1d6204eb381b2357de6efa466273114467b2f849a8aad7270cd05135',
        'de397bb80b3f7968becf850bc5dabfd8329c8ede4bb07dc9ba0625bcc51db0ad',
        (
            (b"                allowed = clean_target(self) and not parsed.query and bool(owner(self.headers))\n            elif parsed.path == '/mundara/my-atlas':\n                from cios.applications.flora.security import require_verified_human\n                allowed = clean_target(self) and not parsed.query and bool(require_verified_human(self.headers))\n",
             b'                allowed = clean_target(self) and not parsed.query and bool(owner(self.headers))\n'),
            (b'                                "recovery_action": "/operations/storage-recovery"}, status=503)\n            elif parsed.path == \'/mundara/my-atlas\':\n                from cios.applications.flora.mundara_atlas_private import page\n                self._html(page(self.headers))\n',
             b'                                "recovery_action": "/operations/storage-recovery"}, status=503)\n'),
            (b"                return\n            if self.path in {'/mundara/my-atlas/update','/mundara/my-atlas/feedback'}:\n                from cios.applications.flora.mundara_atlas_private import submit\n                submit(self,self.path)\n                return\n",
             b'                return\n'),
            (b"                SecurityStore().resolve(cookie_token(self.headers), touch=True)\n                if content_type.startswith('text/html') and (urlparse(self.path).path == '/' or urlparse(self.path).path.startswith(('/mundara/', '/flora/sales/'))):\n",
             b"                SecurityStore().resolve(cookie_token(self.headers), touch=True)\n                if content_type.startswith('text/html') and urlparse(self.path).path.startswith(('/mundara/', '/flora/sales/')):\n"),
            (b'        with navigation(headers):\n            return home(headers)\n',
             b'        with navigation(headers):\n            return home()\n'),
        ),
    ),
    'cios/applications/flora/public_routes.py': (
        '6ec4a3de10742fba1659552a3b0182468c5365e1fac2759498e17624048e32cd',
        '947b4c0ff922c72ae1aba5da193112fe11d5a5b8c1e29c5403c587f81d0e4a31',
        (
            (b"    add((PROFILE,), 'mundara_workbench', 'Profile presentation with separate commercial authority', ('section',))\n    add(('/mundara/how-mundara-knows',), 'mundara_atlas_method', 'Public explanation of existing evidence and analysis owners')\n    add(('/mundara/compare',), 'mundara_atlas_compare', 'Public eligible reading comparison only', ('left','right'))\n",
             b"    add((PROFILE,), 'mundara_workbench', 'Profile presentation with separate commercial authority', ('section',))\n"),
            (b"                    return False\n            if policy.handler == 'mundara_atlas_compare':\n                if selection and (set(selection) != {'left','right'} or any(\n                        path not in experience.PLACES or not experience.PLACES[path].enterprise for path in selection.values())):\n                    return False\n",
             b'                    return False\n'),
        ),
    ),
}


def atlas_predecessor(root, path, current):
    cut=ATLAS_CUTS.get(path)
    if cut is None or sha256(current).hexdigest()!=cut[0]:
        return current
    prior=current
    for new, old in cut[2]:
        assert prior.count(new)==1, 'Unexpected Atlas dispatch/route edit'
        prior=prior.replace(new,old,1)
    assert sha256(prior).hexdigest()==cut[1], 'Unreviewed Atlas owner change'
    assert prior==subprocess.check_output(['git','show',f'{ATLAS_BASE}:{path}'],cwd=root)
    return prior


# P7.2: owner-authorised Groe screen wordmark/copy rename only. Match the
# complete candidate and predecessor digests; undo only exact finite labels.
# Shallow consumer tests can prove the digest-bound reversal without Git.
# Full-history owner checks additionally require the exact pinned Git bytes.
# Unknown edits remain visible to all original assertions; runtime is unchanged.
P72_BRAND_BASE = '8b3ea34ced3470b8512db6619acb03ab3331261a'
P72_BRAND_CUTS = {'cios/applications/flora/banking_explorer.py': ('b2b15950abb75a96a2941edb5c3c2c3ce0293becec9ef3d42c31c5bb987668f8',
                                                 'f531a516f1bb5e7c52f7ba337017ac2b726349aa515858ae948d6fdaddf7ab7f',
                                                 ((b'>groe</a>', b'>FLORA</a>', 1),
                                                  (b'existing Groe views', b'existing FLORA views', 1),
                                                  (b'Explorer | Groe', b'Explorer | FLORA', 1),
                                                  (b'available | Groe', b'available | FLORA', 1),
                                                  (b'Groe interpretation', b'FLORA interpretation', 1))),
 'cios/applications/flora/design_system.py': ('e612f9fa64e7e1ce82584decfa11646e56ebe2a51894464a4a9d4dc15d78963b',
                                              '2805131065f908e1acd82d7707d8d0a8e1f7284eca4e7eaa23199189167de22e',
                                              ((b'not a Groe estimate', b'not a FLORA estimate', 1),
                                               (b'class="wordmark" href="/">groe</a><nav aria-label="Prima'
                                                b'ry product navigation">',
                                                b'class="wordmark" href="/">MUNDARA</a><nav aria-label="Pr'
                                                b'imary product navigation">',
                                                1),
                                               (b'vex-global"><a class="wordmark" href="/">groe</a>',
                                                b'vex-global"><a class="wordmark" href="/">FLORA</a>',
                                                1),
                                               (b'>groe</span>', b'>FLORA</span>', 1))),
 'cios/applications/flora/research_intelligence/macro_views.py': ('44fbbcafc98e90c95c08ac0088919b1eb39cf663b75e2fe151bbe3ca8ffe731d',
                                                                  '79f7589c38dbceb91578570f1cb94ede5fc5a65605b74ca70d3aed9ade935be5',
                                                                  ((b'Groe Global & Macro Intelligence',
                                                                    b'FLORA Global & Macro Intelligence',
                                                                    1),
                                                                   (b'Groe / Global & Macro Intelligence',
                                                                    b'FLORA / Global & Macro Intelligence',
                                                                    1))),
 'cios/applications/flora/research_intelligence/technology_experience.py': ('0e4e917800b36098ae5e70019a41aa27b918413622c909eb5eee09f9191bebf4',
                                                                            'ac5a0f0f4f6bb0146d5b590edfaba9b49e033afa9d0767b1ed21755351bd1b39',
                                                                            ((b'Groe visual experience',
                                                                              b'Flora visual experience',
                                                                              1),)),
 'cios/applications/flora/research_intelligence/unified_views.py': ('274718d2e6738b740bbfac99f938bf503348c56e2364b4f0732986e35abc18a3',
                                                                    'dd29dd520a5ecc5179e7498773e896b3538eeed282f2eef9007d0f28d2705994',
                                                                    ((b'Groe / Commercial intelligence',
                                                                      b'FLORA / Commercial intelligence',
                                                                      1),
                                                                     (b'{title} / Groe',
                                                                      b'{title} / FLORA',
                                                                      1))),
 'cios/applications/flora/visual_v2.py': ('1431e091eca1c44db6c17b4eb6b74abf99dc17227d3dba47260e36a946957674',
                                          '2a5de618c693cabb130faa65a3ba7beb9353e969d721ab5d40817181383a4fd6',
                                          ((b'<title>Groe \xc2\xb7 ', b'<title>FLORA \xc2\xb7 ', 1),)),
 'cios/applications/flora/visual_panels.py': ('5e82329c0308e08fb4527ad7d921e75550aecf0f0f80078f7f1503bb0901eb25',
                                              '1ccd855444fb06cae66ef094fd8e810e97f24ed4d66f5641a0ab2eb77877ab0e',
                                              ((b' \xc2\xb7 Groe</title>', b' \xc2\xb7 FLORA</title>', 2),)),
 'cios/applications/flora/web/app.py': ('359ed2a9141d08b70518807c643fc94e90c5af83883ab6e9d6a9b5d860c2f0e0',
                                        'e3ce594b1d6204eb381b2357de6efa466273114467b2f849a8aad7270cd05135',
                                        ((b'Explore Groe', b'Explore Mundara', 1),
                                         (b'Groe view unavailable', b'Mundara view unavailable', 1),
                                         (b'Ask Groe', b'Ask Flora', 3))),
 'cios/applications/flora/security_web.py': ('c50bd57b8cdd9060755eb3b734041cefa172fe137db797b3ee25fceb87bde81e',
                                             '52133565fee4b610fda82887ff34de96a69437f29cc52a30cdb7d12fbd5ee906',
                                             ((b'Groe workspace owner', b'Mundara workspace owner', 1),
                                              (b'Groe Alpha', b'Mundara Alpha', 1),
                                              (b'Explore Groe', b'Explore Mundara', 2),
                                              (b'<a href="/flora">groe</a>',
                                               b'<a href="/flora">FLORA</a>',
                                               1)))}


def reverse_p72_brand(path, current):
    """Digest-bound, pure presentation reversal usable in shallow checkout tests."""
    cut = P72_BRAND_CUTS.get(path)
    if cut is None or sha256(current).hexdigest() != cut[0]:
        return current
    prior = current
    for new, old, count in cut[2]:
        assert prior.count(new) == count, 'Unexpected P7.2 visible label edit: ' + path
        prior = prior.replace(new, old, count)
    assert sha256(prior).hexdigest() == cut[1], 'Unexpected P7.2 predecessor: ' + path
    return prior


def p72_brand_predecessor(root, path, current):
    prior = reverse_p72_brand(path, current)
    if prior != current:
        # Keep the historical assurance fail-closed when Git data is absent.
        assert prior == subprocess.check_output(['git', 'show', f'{P72_BRAND_BASE}:{path}'], cwd=root)
    return prior


def mundara_predecessor(root, path, current):
    from .groe_li6_control_evolution import predecessor as li6_native_predecessor
    current = li6_native_predecessor(path, current)
    current = p72_brand_predecessor(root, path, current)
    current = atlas_predecessor(root, path, current)
    # P5.7.1 adds precisely the guarded, non-HTTP Source delivery startup call.
    # Retain every earlier owner pin; reverse only this exact two-line hook.
    if (path == 'cios/applications/flora/web/app.py'
            and sha256(current).hexdigest() == 'de397bb80b3f7968becf850bc5dabfd8329c8ede4bb07dc9ba0625bcc51db0ad'):
        hook = (b'    from cios.applications.flora.research_intelligence.source_delivery import run_if_armed as deliver_sources\n'
                b'    deliver_sources(storage, pilot_requested=auto_status.requested)\n')
        anchor = b'    FloraWebHandler.storage_status = storage\n'
        assert current.count(hook + anchor) == 1
        prior = current.replace(hook + anchor, anchor, 1)
        assert sha256(prior).hexdigest() == 'aa162dc41072ebd6bd7cbcab9d0ce28e8985debfda285634cf15bb7410d27014'
        current = prior
    # P5.3 is the owner-approved, finite News industry selector. Historical
    # owner checks receive the exact P5.2 bytes only after verifying the entire
    # new file and reversing just the two selector edits. Current runtime
    # checks still exercise the actual public catalogue and access controls.
    if (path == 'cios/applications/flora/public_routes.py'
            and sha256(current).hexdigest() == '947b4c0ff922c72ae1aba5da193112fe11d5a5b8c1e29c5403c587f81d0e4a31'):
        prior = subprocess.check_output(['git', 'show', '1a8e40d674bc58c8c04c5aa8a200f877d342143c:' + path], cwd=root)
        assert sha256(prior).hexdigest() == '2d81e009117475534d3e7a3e0fb38b4d01b6cb4f6e55fdfef54c2aa0be77ff54'
        selector = b"('period','story','industry')"
        restriction = (b"                if 'industry' in selection and (selection['industry'] not in warm.GALLERY_TARGETS\n"
                       b"                        or selection.get('period','weekly') != 'weekly' or 'story' in selection):\n"
                       b"                    return False\n")
        assert current.count(selector) == current.count(restriction) == 1
        assert current.replace(selector, b"('period','story')", 1).replace(restriction, b'', 1) == prior
        current = prior
    current = e1_predecessor(root, path, current)
    # Public legacy Opportunities now uses the read-only register. Compare
    # every other runtime function against the exact deployed predecessor.
    from .eei2b_compatibility import checked_cut
    if path == 'cios/applications/flora/web/app.py' and sha256(current).hexdigest() == '12c5056484c82be9a882bd1e7a67a3a8c2e05f9753066d8c32c6cd66b914269c':
        head_guard = b'''
            if parsed.path.startswith(('/mundara/', '/industries/technology/experience')):
                from cios.applications.flora import mundara_experience, mundara_warm

                if mundara_warm.workspace_view(parsed.path, dict(parse_qsl(parsed.query, keep_blank_values=True))):
                    with mundara_experience.navigation(self.headers):
                        if not mundara_experience.commercial_navigation():
                            self.send_error(403, ACCESS_UNAVAILABLE)
                            return
'''
        assert current.count(head_guard[1:]) == 1
        current = current.replace(head_guard[1:], b'', 1)
    current = checked_cut(root, path, current, '689376b22df518c2f81569f5984697bdddcfc04b', {
        'cios/applications/flora/web/app.py': ('aa4f4373a47031fcef96be15683d895a1266e6c86755713e206d97463925f19f', ('_flora_opportunities_page',)),
    })
    # R1 adds one GET beside Manage Users using the identical owner check.
    # Match the entire dispatcher and require its exact pre-R1 predecessor.
    if (path == 'cios/applications/flora/web/app.py'
            and sha256(current).hexdigest() == '7d7d666051787b42da0e42950c1a96497cda2e3621eb03fa45c73b2108861856'):
        current = subprocess.check_output(
            ['git', 'show', '9878c560f721492068ef4df3002a31a28127af8d:' + path], cwd=root)
        assert sha256(current).hexdigest() == '04d523d7afb69a1472416ae42dbd93d21a7f7516a174d168d3341dfea314b8fc'
    # Match only the exact Welcome remediation transaction and route cut.
    remediation_pins = {
        'cios/applications/flora/security_store.py': 'c12d19bdef265a29329fc6d6c418e67be484d9be7ff2cc67c8ba1ee0a7777ce2',
        'cios/applications/flora/web/app.py': '04d523d7afb69a1472416ae42dbd93d21a7f7516a174d168d3341dfea314b8fc',
    }
    if sha256(current).hexdigest() == remediation_pins.get(path):
        current = subprocess.check_output(['git', 'show', 'dc61146ace3ebd357977ad1067092a55364aefa6:' + path], cwd=root)
    if path in WELCOME_OWNERS and current == subprocess.check_output(
            ['git', 'show', f'{WELCOME_CUT}:{path}'], cwd=root):
        current = subprocess.check_output(['git', 'show', f'{WELCOME_BASE}:{path}'], cwd=root)
    # Read-only startup diagnostic layered over the exact commissioning hook.
    if path == "cios/applications/flora/web/app.py" and sha256(current).hexdigest() == "dd8d08546401e315b1b32552281f94cc4a51492ce2f350d0fbeec7327daf882c":
        current = subprocess.check_output(["git", "show", "92f173ef65a8f1ef93fcf49727c11bc24f272fc6:" + path], cwd=root)
    # Exact non-HTTP commissioning hook. Preserve all older owner evidence.
    if path == "cios/applications/flora/web/app.py" and sha256(current).hexdigest() == "38acf401a053e25f16bbc2a2a088439a38213979251b8d76f86df860828e45a7":
        current = subprocess.check_output(["git", "show", "d01d26667105f33a6c043544c4570471c9728e21:" + path], cwd=root)
    if path in DEFAULT_EMAIL_PINS and sha256(current).hexdigest() == DEFAULT_EMAIL_PINS[path]:
        current = subprocess.check_output(["git", "show", f"{DEFAULT_EMAIL_BASE}:{path}"], cwd=root)
    if path in ALPHA_PINS and sha256(current).hexdigest() == ALPHA_PINS[path]:
        current = subprocess.check_output(["git", "show", f"{ALPHA_BASE}:{path}"], cwd=root)
    for owner, reviewed, previous in MUNDARA_PRODUCT_CUTS:
        if path == owner and current == subprocess.check_output(
                ['git', 'show', f'{reviewed}:{path}'], cwd=root):
            current = subprocess.check_output(['git', 'show', f'{previous}:{path}'], cwd=root)
    return mundara_public_predecessor(root, path, current)


def predecessor(root, path):
    current = mundara_predecessor(root, path, (Path(root) / path).read_bytes())
    # Project only the exact workspace-owner access cut back to the pinned
    # predecessor. Subsequent or unrelated access changes stay visible.
    if (path == "cios/applications/flora/access.py"
            and sha256(current).hexdigest() == "7f194f4ef0af3502a825c62ab4490154f523eb867d8facc4f7a10cb4495e3cbe"):
        current = subprocess.check_output(["git", "show", "6a93ab409511167667ac5148e50558ea6da34250:" + path], cwd=root)
        assert sha256(current).hexdigest() == "da0abc2923c2c02d93e65c3ba986df879c6a71946b2e6b567dfca08c0c8ceb51"
    current = ceo_predecessor(root,path,current)
    current = gold_route_predecessor(root, path, current)
    if path in PREVIEW_ROUTE_PINS and sha256(current).hexdigest() == PREVIEW_ROUTE_PINS[path]:
        current = subprocess.check_output(["git", "show", f"{PREVIEW_ROUTE_BASE}:{path}"], cwd=root)
    if path == AVIATION_JOURNEY_APP and sha256(current).hexdigest() == FACTORY_PREVIEW_APP:
        current = subprocess.check_output(["git", "show", f"{FACTORY_PREVIEW_BASE}:{path}"], cwd=root)
    if path == AVIATION_JOURNEY_APP and sha256(current).hexdigest() == AVIATION_JOURNEY_SHA256:
        current = subprocess.check_output(["git", "show", f"{AVIATION_JOURNEY_BASE}:{path}"], cwd=root)
    if path == "cios/applications/flora/public_routes.py" and sha256(current).hexdigest() == "0dc12bc420aa94b669253579ff312798d84c5c06a7af775cdc4ef6b194ee5442":
        current = subprocess.check_output(["git", "show", "df6173c186e6469783c732247f4c13aaa961aec4:" + path], cwd=root)
    from tools.research.enterprise_economics_compatibility import predecessor as economics_predecessor
    current = economics_predecessor(root, path, current)
    from tools.research.public_financial_compatibility import predecessor as public_predecessor
    current = public_predecessor(root, path, current)
    if path in LVIR and sha256(current).hexdigest() == LVIR[path]:
        current = subprocess.check_output(["git", "show", f"{LVIR_BASE}:{path}"], cwd=root)
    if path in COHORT and sha256(current).hexdigest() == COHORT[path]:
        current = subprocess.check_output(["git", "show", f"{COHORT_BASE}:{path}"], cwd=root)
    if path in EXPERIENCE and sha256(current).hexdigest() == EXPERIENCE[path]:
        current = subprocess.check_output(["git", "show", f"{EXPERIENCE_BASE}:{path}"], cwd=root)
    if path in BANKING and sha256(current).hexdigest() == BANKING[path]:
        current = subprocess.check_output(["git", "show", f"{BANKING_BASE}:{path}"], cwd=root)
    if path in INTEGRATION and sha256(current).hexdigest() == INTEGRATION[path]:
        current = subprocess.check_output(["git", "show", f"{INTEGRATION_BASE}:{path}"], cwd=root)
    if path not in PINS or sha256(current).hexdigest() != PINS[path]:
        return current
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=root)
