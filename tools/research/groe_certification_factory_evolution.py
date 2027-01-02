"""Exact consolidated certification factory successor; no authority grants."""
from hashlib import sha256
from pathlib import Path
from . import groe_twin_commissioner_evolution as previous
BASE='fe4b7ee61b23e83d042ff60632f2ee2885990fbb'
BASE_TREE='ab58f5b279e4c6cd35af0260047f2230ff379570'
REVIEWER='821fda68cc8a3a610802ad90f2a259593480d05c'
REVIEWER_TREE='4db9fe986712356a5351f4a4ea58a22c647ec9a5'
# The live catalogue remains the independently reviewed bare data object.
# This later reviewer-only Git cut wraps exactly that catalogue for bootstrap.
PACKAGE_BASE='89006dcf2a2e302f10b9ba4165230b0d1343e1bb'
PACKAGE_BASE_TREE='bb64a7c9c735d3e48257457c24ae6b73b154d19f'
PACKAGE_REVIEWER='3c91d4f3dee4870cf620feb786c4b1ee2cb72f0e'
PACKAGE_TREE='0e3af127750c443bff0d51d01a5e4171e7023e75'
PACKAGE_ENVELOPE_SHA='05b58799da9587a9b7f1f547b4f6b5fd6b31915591bd81e3284e1aac2d44a566'
PACKAGE_BASE_PIN_HASHES={'.github/workflows/groe-li7-dispatch.yml': '73f60a216e960c0c6035145148b03ce88044b9eb9f99864451dcd303a0486858', 'cios/applications/flora/integration_attestation.py': '32593f343544febd3b9f2a3b85dd5035d70724138877f28293a641092020d63c', 'cios/applications/flora/integration_inventory_receipt.py': '037df710a2b29a01ff62531b297a92471bec56805afd4ca9af2b3192a92fe3ab'}
RUNTIME_PATHS=('cios/applications/flora/integration_control.py',
 'cios/applications/flora/integration_operator_commission.py',
 'cios/applications/flora/integration_subject_commission.py',
 'cios/applications/flora/integration_workload_handshake.py',
 'cios/applications/flora/memory/structured_facts.py',
 'cios/applications/flora/mundara_atlas.py',
 'cios/applications/flora/mundara_p5.py',
 'cios/applications/flora/mundara_p54.py',
 'cios/applications/flora/mundara_twin_certification.py',
 'cios/applications/flora/research_intelligence/source_registration.py',
 'tools/research/groe_factory_reviewer.py',
 'tools/research/groe_factory_verify.py',
 'cios/applications/flora/integration_certification.py',
 'cios/applications/flora/integration_portfolio_successor.py',
 'docs/flora-runtime/groe-certification-factory/README.md',
 'docs/flora-runtime/groe-certification-factory/intake-calibration.json',
 'tools/research/groe_public_review_catalogue.json',
 'tests/test_groe_portfolio_successor.py',
 'tests/test_groe_certification_readback.py')
NEW_MARKER='cios/applications/flora/integration_portfolio_successor.py'
CHANGES={'.github/workflows/groe-li7-dispatch.yml': 'd319843b70673ca70535dbcd4ec495348eedc8b832b99c7d7f35f41a69831fb7',
 'cios/applications/flora/integration_attestation.py': '58ecd3620e4b8dc029f9fd2c58295a4798da5abf95e5eda89726ee58a102890d',
 'cios/applications/flora/integration_certification.py': '1e0dbab04233f422103736f6976fe0dde5ebfe9b162013d50a6420afc6b1e4bd',
 'cios/applications/flora/integration_control.py': 'bfff21ce2f8a51dc4086d840590bb0a98e0d8bbfb3ffd5fe19a1912b15039541',
 'cios/applications/flora/integration_operator_commission.py': '315ffe06dd405e9a952cb19b4475c6dc9701a74c0c88f0abab39f87c86fa9d1c',
 'cios/applications/flora/integration_portfolio_successor.py': 'c75804b7f48a5321df52f6eb213f17d104f3058155ddc53383f8d73a24b03f5b',
 'cios/applications/flora/integration_subject_commission.py': '7186e5e9234e0b2fe1d712e078a8e3cecbf771ca5c387c7a4ca04c98035fc31d',
 'cios/applications/flora/integration_workload_handshake.py': 'fbd8bcd0e24c82841211b004c9bdaae19af809b27e7fcb7fa6a18f3bfa415836',
 'cios/applications/flora/memory/structured_facts.py': 'b10ee495e16bad93ac08be9b500a6204986cb246409df872a616c50b5c980fb1',
 'cios/applications/flora/mundara_atlas.py': 'b54cd9a45596e9df96c398d220b16de54c1b321fc8f105e43f31f2ac3b75730f',
 'cios/applications/flora/mundara_p5.py': '8cd1e208f4f1dc48ee05f7380e2f430e7ccf39d45052230d9b0e5041cc469070',
 'cios/applications/flora/mundara_p54.py': '26b570fec9f0c940036e8f301619fbe1a681f8987ab015d581baae767637a475',
 'cios/applications/flora/mundara_twin_certification.py': 'a021a325a596b0de2ef4e828ad09bc0b3b5820bfb037dfacb12875440115c323',
 'cios/applications/flora/research_intelligence/source_registration.py': '6fc22287e4bcc857acc0b91fe0beedd4721e9db2c3bba8aa3cfd5ea5e180181c',
 'docs/flora-runtime/groe-certification-factory/README.md': 'b3594802a12077a7d186c6886055fb884bf3088236aafb3e29d188f711caefb6',
 'docs/flora-runtime/groe-certification-factory/intake-calibration.json': '2c9cd07eb3a22945993cfc5a8d6bdb9f6371e44769c858c63421aaea91009be7',
 'tests/test_groe_certification_readback.py': 'ee8a9cceeefa0db53bf7c0f5c3ba662ab3720936967a1712f121ee1372a43aac',
 'tests/test_groe_portfolio_successor.py': '725b7851fd96e3c0c56d08d08edaa5764562a46cf550f6abe079bc7dc83876a3',
 'tools/research/groe_factory_reviewer.py': '010ff359ca078bdb394b8396b22925ba6ed8371af26e6f0c386536ef4d52ef01',
 'tools/research/groe_factory_verify.py': 'f1b04f7235d0e215a7f116a9532ac0bc3322404bda8586f76ec42c17ca7548ba',
 'tools/research/groe_public_review_catalogue.json': 'c2140f8d44e7a664fb1a7669de32253e964a0a2c9527b4600cb5d90db17b71d9'}
CHANGES['cios/applications/flora/integration_inventory_receipt.py']='30104b01e1c4759edf274c5e98ab75471fd1897841cf83e8a92284afce866e6b'
CERTIFICATION_PINS={**previous.PINS,**CHANGES}
PERFORMANCE_BASE='5158034663d0ef9092a6ffdacb1ab373453022b3'
PERFORMANCE_BASE_TREE="03672a748fca5eb19e722bc3630111df8d76d1e8"
PERFORMANCE_REVIEWER='24abf87cda1e6664c318ccd114d84a17528791f9'
PERFORMANCE_TREE='cc8f45758792ee9704924f8232c159e267f177eb'
PERFORMANCE_RUNTIME_PATHS=('cios/applications/flora/integration_portfolio_successor.py', 'tools/research/groe_factory_research_feed.py', 'tests/test_groe_living_research_feed.py', 'tests/test_groe_portfolio_successor.py')
PERFORMANCE_CHANGES={'.github/workflows/groe-li7-dispatch.yml': '0dcb32a7f7412cc4a5c67c2f43af1629a45177bb9a600416a2537d64f6043bb1',
 'cios/applications/flora/integration_attestation.py': '6b064b6d54f4118d983fb7a7cc73e14aa6052548cf05d28f68c581da99323dea',
 'cios/applications/flora/integration_inventory_receipt.py': '1c557e6737e9ac76486b8d2c56b5b697f85e147adb1052fadf8cc4de4f1e3772',
 'cios/applications/flora/integration_portfolio_successor.py': '0a5d79dd2a5b4ad500504ed17274f826de890d9dbbc15f6571825376f52719f0',
 'tests/test_groe_living_research_feed.py': 'a942be68a74d58170d730289b3645fafea520d3c183a167e726ab8b7a9154787',
 'tests/test_groe_portfolio_successor.py': '890323f251e1905153da7c0da57d6cca2584f6911a7eefe96d634d7cabf811a1',
 'tools/research/groe_factory_research_feed.py': '0bf8ef6f7fe7a452dec5c9afc45a57ceb3f69efdacd59e7de8caab0dfba28278'}
PERFORMANCE_PREVIOUS_HASHES={'.github/workflows/groe-li7-dispatch.yml': 'd319843b70673ca70535dbcd4ec495348eedc8b832b99c7d7f35f41a69831fb7',
 'cios/applications/flora/integration_attestation.py': '58ecd3620e4b8dc029f9fd2c58295a4798da5abf95e5eda89726ee58a102890d',
 'cios/applications/flora/integration_inventory_receipt.py': '30104b01e1c4759edf274c5e98ab75471fd1897841cf83e8a92284afce866e6b',
 'cios/applications/flora/integration_portfolio_successor.py': 'c75804b7f48a5321df52f6eb213f17d104f3058155ddc53383f8d73a24b03f5b',
 'tests/test_groe_living_research_feed.py': 'b12997bf380898e139a3a3098688f556e60fe16bc288b43c164c21c1fc9f9b72',
 'tests/test_groe_portfolio_successor.py': '725b7851fd96e3c0c56d08d08edaa5764562a46cf550f6abe079bc7dc83876a3',
 'tools/research/groe_factory_research_feed.py': 'e3d8bc5b700c9e5f3d47a1df876805993c5ea4392f465e0211876b52d8dfb74e'}
PERFORMANCE_REVERSE_EDITS={'.github/workflows/groe-li7-dispatch.yml': [(69,
                                              70,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/gro'
                                               b'e-li7-review.yml@3c91d4f3dee4870cf620feb786c4b1e'
                                               b'e2cb72f0e\n']),
                                             (83,
                                              84,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/gro'
                                               b'e-li7-review.yml@3c91d4f3dee4870cf620feb786c4b1e'
                                               b'e2cb72f0e\n'])],
 'cios/applications/flora/integration_attestation.py': [(31,
                                                         32,
                                                         [b"ON_DEMAND_REVIEWER = '3c91d4f3dee487"
                                                          b"0cf620feb786c4b1ee2cb72f0e'\n"])],
 'cios/applications/flora/integration_inventory_receipt.py': [(38,
                                                               39,
                                                               [b"REVIEWER='3c91d4f3dee4870cf620fe"
                                                                b"b786c4b1ee2cb72f0e'\n"])],
 'cios/applications/flora/integration_portfolio_successor.py': [(93, 123, []),
                                                                (130,
                                                                 131,
                                                                 [b'    proposals={}; old_record'
                                                                  b's={}; newrows=[]\n']),
                                                                (151,
                                                                 158,
                                                                 [b'        rec=control._get(db,'
                                                                  b'pid);grant=control._policy(d'
                                                                  b'b,pid)\n',
                                                                  b'        require(rec is not N'
                                                                  b"one and rec['state']=='recur"
                                                                  b"ring' and rec['operator_comm"
                                                                  b"ission']==s['previous_manife"
                                                                  b"st_sha256']\n"]),
                                                                (192,
                                                                 193,
                                                                 [b'    return newrows,old_recor'
                                                                  b'ds,proposals\n']),
                                                                (212,
                                                                 213,
                                                                 [b'    rows,prior,proposals=_ex'
                                                                  b'isting(db,op,control,old,anc'
                                                                  b'hor,s,rows,entries)\n']),
                                                                (219, 220, []),
                                                                (234, 238, [])],
 'tests/test_groe_living_research_feed.py': [(165, 212, [])],
 'tests/test_groe_portfolio_successor.py': [(182, 230, [])],
 'tools/research/groe_factory_research_feed.py': [(14, 15, []),
                                                  (29, 31, []),
                                                  (42, 43, [b'def git(*args, cwd=None):\n']),
                                                  (45,
                                                   46,
                                                   [b'                                       timeo'
                                                    b'ut=120)\n']),
                                                  (118,
                                                   177,
                                                   [b'        size = int(git("cat-file", "-s", blo'
                                                    b'b, cwd=cwd))\n',
                                                    b'        require(0 < size <= MAX_INPUT_BYTES)'
                                                    b'\n',
                                                    b'        yield path, status\n']),
                                                  (217, 218, []),
                                                  (223,
                                                   225,
                                                   [b'        for path, status in _delta(parent, c'
                                                    b'ommit, cwd):\n']),
                                                  (237, 240, [])]}
PINS={**CERTIFICATION_PINS,**PERFORMANCE_CHANGES}
PREVIOUS_HASHES={'.github/workflows/groe-li7-dispatch.yml': 'eedd09412b709f1dfecd4811f4e0cbc20eff76bc3e0e1b45a89a3e0180ef69da',
 'cios/applications/flora/integration_attestation.py': '5f952657189acd92bd5318885465a140a696f3a51cfd4fbd5a39e6312dd11450',
 'cios/applications/flora/integration_control.py': 'e0221b1719c1ffa9447a473ec768be52b1742bf9bba2f84ab8eb875e18aa23c8',
 'cios/applications/flora/integration_operator_commission.py': '0f82dbe9a67254594f1c80f4ad0e7b6e4884289f526ed75355c350442ad50368',
 'cios/applications/flora/integration_subject_commission.py': 'b5e7d6bef51c78ac26031908d76ed1a498f48077473c1a1d45d3e08f9f9ca474',
 'cios/applications/flora/integration_workload_handshake.py': '159393f8f442d6bd9df954a10b2e1a28a9f013c94a2748590fae502e41364323',
 'cios/applications/flora/memory/structured_facts.py': '2ae4bf46375b55f95f2baa957724ba0488292d8a127cff83a3392c699000fa0f',
 'cios/applications/flora/mundara_atlas.py': '59b03c80d890c4308f27ed6ca0441a7f81590de57bafa6b1b7090dac06ccfedd',
 'cios/applications/flora/mundara_p5.py': '63b78379775fab8847497e6fbd38e03181fbfbfd443eee1dccb83698f661ada8',
 'cios/applications/flora/mundara_p54.py': 'a49b144d38e29d86f7bf7de58ce4d05f4937f63d54c0ffeed26c067302990421',
 'cios/applications/flora/mundara_twin_certification.py': 'af7764a6258a64dc03d28b73c996b1d853a41f63af1cf2f51c9b0faf5b7d5868',
 'cios/applications/flora/research_intelligence/source_registration.py': '32e00f7785f1e07cf88ef80c595c240bff66337e49c9b7d5665cfe8a6e510fe3',
 'tools/research/groe_factory_reviewer.py': 'a81bc2a64f88fc117bd43d6f3a538f8468462720f25d6d2ea05150a4acac5493',
 'tools/research/groe_factory_verify.py': '1ad71f54839f5994bc4d2708322439cd84214a45c61f24781a18f26becc0ed74'}
REVERSE_EDITS={'.github/workflows/groe-li7-dispatch.yml': [(69,
                                              70,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@00e'
                                               b'6231dabba3e5092c90dc44f67c1f645bd6a73\n']),
                                             (83,
                                              84,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@00e'
                                               b'6231dabba3e5092c90dc44f67c1f645bd6a73\n'])],
 'cios/applications/flora/integration_attestation.py': [(31,
                                                         32,
                                                         [b"ON_DEMAND_REVIEWER = '00e6231dabba3e5092c90dc44f67c1f645"
                                                          b"bd6a73'\n"])],
 'cios/applications/flora/integration_control.py': [(271, 273, [])],
 'cios/applications/flora/integration_operator_commission.py': [(17, 18, []),
                                                                (71,
                                                                 77,
                                                                 [b"    require(len(aviation)==1 and aviation[0]['id"
                                                                  b"entity']['type']=='industry')\n"]),
                                                                (147, 149, []),
                                                                (218, 223, []),
                                                                (259, 269, []),
                                                                (295, 299, [b"    if state['phase']=='aviation':\n"]),
                                                                (358, 362, []),
                                                                (390, 401, [])],
 'cios/applications/flora/integration_subject_commission.py': [(178,
                                                                192,
                                                                [b"        binding=_binding(entry,scope); t=(scope['ent"
                                                                 b"erprise_id'],entry['policy']['lane'])\n"]),
                                                               (277, 286, [])],
 'cios/applications/flora/integration_workload_handshake.py': [(38, 44, [])],
 'cios/applications/flora/memory/structured_facts.py': [(47, 51, []),
                                                        (207, 212, [b'        return False\n']),
                                                        (241, 243, [])],
 'cios/applications/flora/mundara_atlas.py': [(257,
                                               258,
                                               [b'                     +f\'<div class="atlas-region-body"><h3>{x._link('
                                                b"route,names[key])}</h3>{marker}'+certification.directory_status("
                                                b')\n'])],
 'cios/applications/flora/mundara_p5.py': [(378,
                                            382,
                                            [b'    certification = subject_status() if place.parent and (place.enterpri'
                                             b"se or place.parent == ROOT) else ''\n"])],
 'cios/applications/flora/mundara_p54.py': [(172,
                                             173,
                                             [b'            f\'<div class="p54-card-foot"><span>{esc(qualifier)}</spa'
                                              b'n><span>Explore \xe2\x86\x92</span></div>{directory_status()}</div></'
                                              b"a></article>')\n"])],
 'cios/applications/flora/mundara_twin_certification.py': [(66,
                                                            73,
                                                            [b'def directory_status():\n',
                                                             b'    """Blank until a current public certificate is avail'
                                                             b'able from its owner.\n',
                                                             b'\n',
                                                             b'    No assessment label or example mark on an uncertifie'
                                                             b'd profile. The future\n',
                                                             b'    positive badge must be fed by the owning authority, '
                                                             b'never a caller flag.\n',
                                                             b'    """\n',
                                                             b"    return ''\n"]),
                                                           (75,
                                                            77,
                                                            [b'def subject_status():\n',
                                                             b'    """Same fail-closed, positive-only policy for enterp'
                                                             b'rise/industry titles."""\n',
                                                             b"    return ''\n"]),
                                                           (86, 95, []),
                                                           (98,
                                                            99,
                                                            [b'            \'<span class="atlas-certification-state"'
                                                             b">No certificates published yet</span>'\n"])],
 'cios/applications/flora/research_intelligence/source_registration.py': [(13, 14, []),
                                                                          (56, 75, []),
                                                                          (81,
                                                                           82,
                                                                           [b'    require(policy["schema"] == "groe-st'
                                                                            b'anding-source-registration-v1"\n']),
                                                                          (95,
                                                                           98,
                                                                           [b'                  "max_revisions", "max_'
                                                                            b'atoms_per_revision"))\n']),
                                                                          (114, 128, []),
                                                                          (134,
                                                                           136,
                                                                           [b'               and any(url.startswith(pr'
                                                                            b'efix) for prefix in c["prefixes"])]\n']),
                                                                          (376, 404, [])],
 'tools/research/groe_factory_reviewer.py': [(75,
                                              76,
                                              [b'    keys(value,("candidate_axes","source_axes","source_sign"))\n']),
                                             (77,
                                              78,
                                              [b'    return ver.MoneyNormalization(tuple(value["candidate_axes"]),tup'
                                               b'le(value["source_axes"]),value["source_sign"])\n'])],
 'tools/research/groe_factory_verify.py': [(40,
                                            41,
                                            [b'    "\xc2\xa3000": ("GBP", 3), "\xc2\xa3 000": ("GBP", 3), "\xc2\xa3m"'
                                             b': ("GBP", 6), "\xc2\xa3 million": ("GBP", 6), "\xc2\xa3million": ("GBP",'
                                             b' 6), "\xc2\xa3 millions": ("GBP", 6), "\xc2\xa3bn": ("GBP", 9),\n']),
                                           (58, 59, []),
                                           (236,
                                            243,
                                            [b'    require(set(m.source_axes) <= {value for _, value in rule.contex'
                                             b't})\n']),
                                           (276, 278, []),
                                           (286,
                                            288,
                                            [b'    require(set(m.source_axes) <= {value for _, value in rule.contex'
                                             b't})\n']),
                                           (297, 303, []),
                                           (340, 343, []),
                                           (361,
                                            363,
                                            [b'            f"candidate unit {rule.money.candidate_axes[4]}; sign {rule.'
                                             b'money.source_sign}")\n'])]}

PREVIOUS_HASHES['cios/applications/flora/integration_inventory_receipt.py']='e794db6a3cbe3eabd61a9d0892b760d49286d8ad058e6ce5c720029b10de38e1'
REVERSE_EDITS['cios/applications/flora/integration_inventory_receipt.py']=[(38, 39, [b"REVIEWER='00e6231dabba3e5092c90dc44f67c1f645bd6a73'\n"])]

# Independent successor-lane recovery, exact bare and immutable reviewer.
LANE_BASE='d2020ec7555f55a96ffe81861b2c459faafb3988'
LANE_BARE='c46bce063ba7adb308a3059c5832d9bb876c6b0a'
LANE_BARE_TREE='e670bc77690878a0f89b242d632757e2c48272f3'
LANE_REVIEWER='65fdc8a173e428d4cc7817e6c80eeb436ab6b7b7'
LANE_REVIEWER_TREE='5aff3a2c9465b93316b0a916d98295caec1bcb1f'
LANE_ENVELOPE_SHA='e9ac6da0a577a5ced32c1369bf419b7a8859c5260f433aa52f45502dcefae218'
LANE_CHANGES={'.github/workflows/groe-li7-dispatch.yml': '6e2e8ea047812ed2fd789c835683a731d5edcde466281c47ab1071513e1fe1d0',
 'cios/applications/flora/integration_attestation.py': '5194b4a49be4aadacc247166102a22cddc397b919dc564efd08a041e8e2eadcc',
 'cios/applications/flora/integration_inventory_receipt.py': 'e746d53c9a5c1d345015b2a74a26e32ed127b190873b6dc8a04ab109bda2d074',
 'cios/applications/flora/integration_operator_commission.py': 'ff66b0b35af5d793085d7732fe2278478622e04d619b4e611767fa7d1172e3ee',
 'cios/applications/flora/integration_portfolio_successor.py': '7d9aa11edfe428ca7c1e356e042faf5d01f0a61c3a907e4afe2e74204764cce5',
 'cios/applications/flora/integration_workload_handshake.py': '263c2dda1ca770a345f6cef528ab9443c9364a46416b1886b2be4ae9f5971b31',
 'docs/flora-runtime/groe-certification-factory/independent-lanes-recovery.md': '0c7ef4b64f8df7445b8c1d3f43313bdef735e6acbc32d3952bbdcc0419305475',
 'tests/test_groe_independent_lanes.py': 'c132fc087889c1d12e3ce893c3e6099d0d07bcf972546e88440dd7100b0fb841',
 'tests/test_groe_live_workload_handshake.py': '6c82832c26399ef087d28cedda18aa04fb8c3ac931b38eff9793495ba742dc8c',
 'tools/research/groe_factory_reviewer.py': 'f473605feafcefb23cb6fdbff6d953cd65f560a46c126b12b655374e1eded367',
 'tools/research/groe_public_review_catalogue.json': 'd843f9b3281bac0f8fe920e5898f46c003d77168bc8599ca14a682243b1e5809'}
LANE_PREVIOUS_HASHES={'.github/workflows/groe-li7-dispatch.yml': '0dcb32a7f7412cc4a5c67c2f43af1629a45177bb9a600416a2537d64f6043bb1',
 'cios/applications/flora/integration_attestation.py': '6b064b6d54f4118d983fb7a7cc73e14aa6052548cf05d28f68c581da99323dea',
 'cios/applications/flora/integration_inventory_receipt.py': '1c557e6737e9ac76486b8d2c56b5b697f85e147adb1052fadf8cc4de4f1e3772',
 'cios/applications/flora/integration_operator_commission.py': '315ffe06dd405e9a952cb19b4475c6dc9701a74c0c88f0abab39f87c86fa9d1c',
 'cios/applications/flora/integration_portfolio_successor.py': '0a5d79dd2a5b4ad500504ed17274f826de890d9dbbc15f6571825376f52719f0',
 'cios/applications/flora/integration_workload_handshake.py': 'fbd8bcd0e24c82841211b004c9bdaae19af809b27e7fcb7fa6a18f3bfa415836',
 'tests/test_groe_live_workload_handshake.py': '1c29bcbbe96dd5ef9cbf226f074f11688e9ac74974b8923fdee397ddbb7cf234',
 'tools/research/groe_factory_reviewer.py': '010ff359ca078bdb394b8396b22925ba6ed8371af26e6f0c386536ef4d52ef01',
 'tools/research/groe_public_review_catalogue.json': 'c2140f8d44e7a664fb1a7669de32253e964a0a2c9527b4600cb5d90db17b71d9'}
LANE_REVERSE_EDITS={'.github/workflows/groe-li7-dispatch.yml': [(69,
                                              70,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@24a'
                                               b'bf87cda1e6664c318ccd114d84a17528791f9\n']),
                                             (83,
                                              84,
                                              [b'    uses: rdidale-jpg/CIOS/.github/workflows/groe-li7-review.yml@24a'
                                               b'bf87cda1e6664c318ccd114d84a17528791f9\n'])],
 'cios/applications/flora/integration_attestation.py': [(31,
                                                         32,
                                                         [b"ON_DEMAND_REVIEWER = '24abf87cda1e6664c318ccd114d84a1752"
                                                          b"8791f9'\n"]),
                                                        (71, 72, [b'def scheduled_mode():\n']),
                                                        (77, 78, [b'        return commission.effective_mode(mode)\n']),
                                                        (189, 190, []),
                                                        (194,
                                                         195,
                                                         [b'            require(managed_event(self.event) and schedu'
                                                          b'led_mode()==self.scheduled_authority and self.scheduled_'
                                                          b"authority!='disabled'\n"]),
                                                        (224, 225, []),
                                                        (235, 240, [b'        scheduled=scheduled_mode()\n']),
                                                        (280,
                                                         281,
                                                         [b'    return Verified(trust,exp,digest(review),digest(queu'
                                                          b'e),digest(offer) if offer is not None else None,event,sc'
                                                          b"heduled,catalogue=catalogue,main_sha=claims['sha'])\n"])],
 'cios/applications/flora/integration_inventory_receipt.py': [(38,
                                                               39,
                                                               [b"REVIEWER='24abf87cda1e6664c318ccd114d84a17528791f9'\n"])],
 'cios/applications/flora/integration_operator_commission.py': [(226, 227, [b'def effective_mode(base):\n']),
                                                                (230, 235, [b"        return _current()['mode']\n"]),
                                                                (272,
                                                                 273,
                                                                 [b"        return 'successor','proposal' if 'propos"
                                                                  b"al' in modes.values() else 'deliver'\n"]),
                                                                (277, 278, [b"        return 'aviation',phase\n"]),
                                                                (279,
                                                                 280,
                                                                 [b"    return 'portfolio','proposal' if 'proposal' "
                                                                  b"in others else 'deliver'\n"]),
                                                                (288,
                                                                 290,
                                                                 [b'            phase,mode=_phase(db,state)\n',
                                                                  b'        state.update(phase=phase,mode=mode)\n']),
                                                                (300,
                                                                 301,
                                                                 [b"        if state['mode']=='proposal':\n",
                                                                  b"            require(pid not in state['receipt']["
                                                                  b"'continued'])\n"]),
                                                                (308, 332, []),
                                                                (337,
                                                                 337,
                                                                 [b"    require(state['mode'] in ('proposal','delive"
                                                                  b"r') and att.managed_event(verified.event)\n",
                                                                  b"            and verified.main_sha==state['plan']"
                                                                  b"['commit']\n",
                                                                  b'            and verified.scheduled_authority==st'
                                                                  b"ate['mode']\n",
                                                                  b'            and verified.catalogue==att.catalogu'
                                                                  b'e_pin())\n']),
                                                                (338, 343, []),
                                                                (347, 348, [b'        _receipt(db,state)\n']),
                                                                (364, 365, []),
                                                                (367,
                                                                 368,
                                                                 [b"            and verified.scheduled_authority=='p"
                                                                  b"roposal' and state['mode']=='proposal'\n"]),
                                                                (369,
                                                                 370,
                                                                 [b"    marker=b['public_binding']['marker']; pid,sp"
                                                                  b'ec=_spec(state,marker)\n']),
                                                                (372, 373, [b'        _receipt(db,state)\n']),
                                                                (407,
                                                                 409,
                                                                 [b"    require(state['mode']=='deliver' and rec['op"
                                                                  b"erator_commission']==state['pin']\n"]),
                                                                (413,
                                                                 414,
                                                                 [b"    pid,spec=_spec(state,b['public_binding']['ma"
                                                                  b"rker'])\n"]),
                                                                (416, 417, [b'        _receipt(db,state)\n'])],
 'cios/applications/flora/integration_portfolio_successor.py': [(58,
                                                                 66,
                                                                 [b"        d._keys(lane,('previous_policy_sha256','"
                                                                  b"source_category_ids'))\n"]),
                                                                (82, 83, [b'def _preserve(old, new):\n']),
                                                                (87, 93, []),
                                                                (114,
                                                                 147,
                                                                 [b"    prior_sha=old.get('successor_sha256')\n",
                                                                  b'    require(att.hex_value(prior_sha,64))\n',
                                                                  b'    history=op._stored(db,HISTORY+prior_sha)\n',
                                                                  b'    require(history is not None and att.digest(h'
                                                                  b"istory)==old['history_sha256']\n",
                                                                  b"            and history['successor_sha256']==pri"
                                                                  b'or_sha\n',
                                                                  b"            and sorted(history['records'])==old["
                                                                  b"'continued']\n",
                                                                  b"            and pid not in old['continued'] and "
                                                                  b"pid not in history['predecessor']['specs']\n",
                                                                  b'            and op._stored(db,op.PREFIX+history['
                                                                  b"'predecessor']['manifest_sha256'])==history['pre"
                                                                  b"decessor']\n",
                                                                  b"            and current['binding']['policy']==ro"
                                                                  b"w['binding']['policy']\n",
                                                                  b"            and s['previous_catalogue']==att.cat"
                                                                  b'alogue_binding(att.catalogue_pin())\n',
                                                                  b"            and control.operator._tables(db)=='c"
                                                                  b"urrent'\n"]),
                                                                (185,
                                                                 185,
                                                                 [b"        _preserve(current['binding']['policy'],p"
                                                                  b')\n']),
                                                                (186, 189, [])],
 'cios/applications/flora/integration_workload_handshake.py': [(47,
                                                                50,
                                                                [b'    return {"status":"workload_identity_verified","p'
                                                                 b'urpose":"portfolio_configuration",\n']),
                                                               (54, 57, [])],
 'tests/test_groe_live_workload_handshake.py': [(110,
                                                 111,
                                                 [b'        assert sha256(inventory.predecessor(p,on_demand.predeces'
                                                  b'sor(p,Path(p).read_bytes()))).hexdigest()==operator.PINS[p]\n'])],
 'tools/research/groe_factory_reviewer.py': [(408,
                                              410,
                                              [b'    check(mode in ("dry","proposal","deliver") and type(budget) is i'
                                               b'nt and 1<=budget<=10\n']),
                                             (414, 417, []),
                                             (420, 423, []),
                                             (464, 497, []),
                                             (628,
                                              630,
                                              [b'    keys(receipt,("status","purpose","reviewer_sha","deployment_sha"'
                                               b',"run_id","run_attempt","mode","catalogue","production_authority","c'
                                               b'anonical_mutations"))\n']),
                                             (634,
                                              635,
                                              [b'          and receipt["canonical_mutations"]==0 and receipt["mode"] '
                                               b'in ("proposal","deliver"))\n']),
                                             (643, 648, [b'    public_catalogue(config)\n']),
                                             (750,
                                              754,
                                              [b'        if mode!="dry" and (result["outcomes"].get("uncertain_delive'
                                               b'ry") or\n',
                                               b'            not (result["outcomes"].get("promoted") or (rotation is '
                                               b'not None and result["outcomes"].get("replayed"))\n',
                                               b'                 if mode=="deliver" else result["outcomes"].get("awa'
                                               b'iting_owner_activation"))):\n'])],
 'tools/research/groe_public_review_catalogue.json': [(5207, 5546, []),
                                                      (5755,
                                                       5756,
                                                       [b'      "proposal_group": "22b493a6c17427bd82723267829881894ef'
                                                        b'006d3aeba091ed329187a66cc2c00",\n']),
                                                      (5785, 5806, [])]}
PERFORMANCE_PINS=PINS
PINS={**PERFORMANCE_PINS,**LANE_CHANGES}

def lane_predecessor(path,raw):
    if path not in LANE_PREVIOUS_HASHES or sha256(raw).hexdigest()!=LANE_CHANGES[path]:
        return raw
    lines=raw.splitlines(keepends=True)
    for a,b,old in reversed(LANE_REVERSE_EDITS[path]):lines[a:b]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==LANE_PREVIOUS_HASHES[path]
    return prior

def active_pins(root):
    root=Path(root)
    markers=set(LANE_CHANGES)-set(LANE_PREVIOUS_HASHES)
    if any((root/p).exists() or (root/p).is_symlink() for p in markers) or any(
          (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h for p,h in LANE_CHANGES.items()):
        return PINS
    return PERFORMANCE_PINS

def present(root):
    root=Path(root)
    return any((root/p).exists() or (root/p).is_symlink() for p in
               (NEW_MARKER,'cios/applications/flora/integration_certification.py',
                'tests/test_groe_portfolio_successor.py')) or any(
        (root/p).is_file() and sha256((root/p).read_bytes()).hexdigest()==h for p,h in CHANGES.items())

def performance_predecessor(path,raw):
    raw=lane_predecessor(path,raw)
    if path not in PERFORMANCE_CHANGES or sha256(raw).hexdigest()!=PERFORMANCE_CHANGES[path]:
        return raw
    lines=raw.splitlines(keepends=True)
    for a,b,old in reversed(PERFORMANCE_REVERSE_EDITS[path]):lines[a:b]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==PERFORMANCE_PREVIOUS_HASHES[path]
    return prior


def predecessor(path,raw):
    raw=performance_predecessor(path,raw)
    if path not in REVERSE_EDITS or sha256(raw).hexdigest() not in (CHANGES[path],PACKAGE_BASE_PIN_HASHES.get(path)):return raw
    lines=raw.splitlines(keepends=True)
    for a,b,old in reversed(REVERSE_EDITS[path]):lines[a:b]=old
    prior=b''.join(lines)
    assert sha256(prior).hexdigest()==PREVIOUS_HASHES[path]
    return prior

def assert_exact_successor(root):
    from . import groe_managed_activation_owner_evolution as managed
    managed._assert_pins(root,active_pins(root))
    for path,h in previous.PINS.items():
        assert sha256(predecessor(path,(Path(root)/path).read_bytes())).hexdigest()==h
