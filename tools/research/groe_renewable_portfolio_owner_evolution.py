"""Exact renewable portfolio successor, for protected validation only.

Rob approved the described engineering candidate and validation on 1 January.
The independently inspected connected commit has the exact reviewed local
tree and base. This records the candidate for validation, not an accepted
production release, new Source/identity grant, or configuration approval.
"""
from hashlib import sha256
from pathlib import Path
from . import groe_reviewer_isolation_owner_evolution as isolation
from . import groe_managed_activation_owner_evolution as managed

APPROVED_HEAD='bcd2955cebcd50e3203a76c9b5ab9e2dd4dc780b'
APPROVED_TREE='9cc64b21bb2a11f7415ef03d53e7710b537fc415'
BASE='8c9a3f16ef30ab97ad5614e8558b3efd7676edf8'
REVIEWER=APPROVED_HEAD
DISPATCH=isolation.DISPATCH
NEW_MARKER='tests/test_groe_li9_renewable_portfolio_owner_evolution.py'
REGRESSION='tests/test_groe_renewable_portfolio.py'
DOC='docs/flora-runtime/groe-autonomous-factory/renewable-portfolio.md'
CHANGES={'.github/workflows/groe-li7-dispatch.yml': '696862e8610000f700d0c0fbaf7c8eb4fe24fa7a6179b7794359dc61fbb0f46c', 'cios/applications/flora/research_intelligence/source_delivery.py': '88129141c9c14285b4fd00e37901646373979a0638c3aca4fc6e6247d3ff6098', 'cios/applications/flora/research_intelligence/standing_source_transition.py': '0e5212fc0443df807265a8f718ae5416c58415cf7d9c9a8ddf88744eabd737d0', 'tools/research/groe_factory_reviewer.py': 'e25bd731d813c28f5a55bf4ea50d245db9067a655536220f15ea55ff6d6e7e8c', 'tools/research/groe_factory_series.py': 'f9df10dbbdcd18b93c253b68bf220cc50dd673d35d46e731466109b15748031b'}
RUNTIME=tuple(path for path in CHANGES if path!=DISPATCH)
PINS={**isolation.PINS,**CHANGES}

def present(root):
    root=Path(root)
    for path in (NEW_MARKER,*[p for p in CHANGES if p not in isolation.PINS]):
        target=root/path
        if target.exists() or target.is_symlink():return True
    return any((root/path).is_file() and sha256((root/path).read_bytes()).hexdigest()==digest
               for path,digest in CHANGES.items())

def assert_exact_successor(root):
    managed._assert_pins(root,PINS)
