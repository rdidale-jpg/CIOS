"""Exact owner-approved LI-8 succession; assurance only, never authority.

Owner approval: exact b0630d1cd9b18d39f8b252506885158e654633af
against 32b1a385d4ff0006b000ab7bb22c35e9e203e0bf, tree
917730a9af568b61f28615ab35e5bf99392619ea. Approves the protected
code boundary for fresh validation, not Source rights, identity, live
activation, scheduling or release. Historical cuts and baselines remain
unchanged. Accept the complete reviewed set only, never mixed successors.
"""
from hashlib import sha256
from pathlib import Path

APPROVED_HEAD='b0630d1cd9b18d39f8b252506885158e654633af'
APPROVED_TREE='917730a9af568b61f28615ab35e5bf99392619ea'
PREDECESSOR='32b1a385d4ff0006b000ab7bb22c35e9e203e0bf'
FLORA='cios/applications/flora/'
MEMORY=FLORA+'memory/service.py'
FACTS=FLORA+'memory/structured_facts.py'
AUTOMATIC=FLORA+'blueprint_import/automatic_promotion.py'
PINS={
    FLORA+'blueprint_import/promotion.py':'3cfee1b20e2768380e197934edf823dd17ceecb07e25162673574c93238a76fd',
    FLORA+'blueprint_import/planning.py':'1bec730c93efc2f0517232c83fe88845c3bb37d25a7f6b0b194ad073ba3bd761',
    FLORA+'blueprint_import/lifecycle.py':'202409cfcd0b40100f7c158eca62e5b47ca962ffce71a8aae426ac4aaed17fc8',
    AUTOMATIC:'ccb54285c222d560d6773b121f8e1b42dd99109be764075f3bbf1b4a87ec64d8',
    FLORA+'blueprint_import/integration_handoff.py':'45f42252ba875e7add8859635d8d77bd5207d1e85273583e6102e7bc6033d739',
    FLORA+'integration_delivery.py':'d4795772dfb0d5ed29f5681074160ee5b7f7da6e2467f00344955a65a4edd0ac',
    FLORA+'integration_control.py':'aaef18c6d1f6e6b8ee757850a1c6d17ce0b0517e76c10d7df0f1b03148df8c52',
    FLORA+'integration_policy_operator.py':'cccb74bbd4d7dde44aa2faf5f00ec47b5e104df1e9b476e9d28e2aef1acb847f',
    FLORA+'integration_attestation.py':'7bfd1818da87d336fa3fa8273996e18df2a4cb7e389e4a6c76a619bbad0ded9d',
    MEMORY:'718fa924b00b89e3f51256da1c562fe11fe7b7370c2056777a82508ae4333f9e',
    FACTS:'032536e692a7eda60a1bd70f49a5a53b9b0d32f9ed7091ed456af83a59a24204',
    FLORA+'memory/financial_projection.py':'8aa98542c3d6b15d1046a009c2119c7081ac862017a45df7ace44ecd8e3dd431',
    FLORA+'research_intelligence/integration_source_authority.py':'d161175e838fbe71abfeee6ef3824c15e80c28c99d26fef30699bf3a613c503d',
}

# Reverse precisely the two reviewed insertions. The existing LI-2 AST
# comparison still receives the identical previous successor bytes.
VOCABULARY=b'''    "reported_factual_attribute": {"domain": "reported_facts", "attribute_prefix": "reported_facts.", "required": ("canonical_enterprise_id", "evidence_id", "page_reference", "affected_attribute", "value", "period", "state"), "states": ("actual",)},
'''
PROJECTION_GUARD=b'''        if observation.observation_type == "reported_factual_attribute":
            # The new type is not a generic free-text projection escape hatch.
            from . import structured_facts
            from ..research_intelligence.source_lifecycle import current_support
            refs=observation.supporting_evidence_ids
            if len(refs)!=1: raise ValueError("Structured fact requires exactly one Evidence")
            e=self.evidence.get(refs[0])
            if e is None: raise ValueError("Structured fact Evidence unavailable")
            axis=structured_facts.validate(e)
            if (axis[0]!=observation.enterprise_id or e["affected_attribute"]!=key
                or e["supported_claim"]!=observation.atomic_statement
                or axis[4].split("/")[-1]!=observation.observation_date
                or observation.human_provenance.get("effective_period")!=axis[4]
                or observation.human_provenance.get("scope")!=axis[1]
                or not current_support(e)):
                raise ValueError("Structured fact projection binding changed")
'''
MEMORY_PREDECESSOR='a8286aa7872c5b95d02f6bc8e45203871781466829ffee629a7d40adc53988f0'

def memory_predecessor(raw):
    assert sha256(raw).hexdigest()==PINS[MEMORY],'Unreviewed LI-8 memory successor'
    for insertion in (VOCABULARY,PROJECTION_GUARD):
        assert raw.count(insertion)==1,'Reviewed LI-8 memory insertion missing or repeated'
        raw=raw.replace(insertion,b'',1)
    assert sha256(raw).hexdigest()==MEMORY_PREDECESSOR,'Previous memory owner changed'
    return raw

def present(root):
    """Presence of any new owner marker selects the full successor contract.

    A dangling symlink or a partial mix may not fall back to predecessor
    acceptance. Exact earlier isolated contracts without any v2 marker
    retain their original verifier.
    """
    from . import groe_operational_owner_evolution as operational
    if operational.present(root): return True
    root=Path(root)
    marker=root/FACTS
    if marker.exists() or marker.is_symlink(): return True
    # All reviewed *changed* v2 modules are markers, not only the primary
    # owner. Unchanged shared predecessors must not select this successor.
    for path in (MEMORY,AUTOMATIC,FLORA+'blueprint_import/integration_handoff.py',
                 FLORA+'integration_delivery.py',FLORA+'integration_control.py',
                 FLORA+'integration_policy_operator.py',
                 FLORA+'research_intelligence/integration_source_authority.py'):
        target=root/path
        if target.is_file() and sha256(target.read_bytes()).hexdigest()==PINS[path]:
            return True
    return False

def active_pins(root):
    from . import groe_operational_owner_evolution as operational
    return operational.active_pins(root) if operational.present(root) else PINS

def assert_exact_successor(root):
    from . import groe_operational_owner_evolution as operational
    if operational.present(root):
        operational.assert_exact_successor(root)
        return
    root=Path(root)
    for path,expected in PINS.items():
        relative=Path(path)
        target=root/relative
        assert (target.is_file() and not target.stat().st_mode&0o111 and
                not any((root/Path(*relative.parts[:i])).is_symlink()
                        for i in range(1,len(relative.parts)+1))), 'Unreviewed LI-8 owner file type/mode: '+path
        assert sha256(target.read_bytes()).hexdigest()==expected,'Unreviewed LI-8 owner companion: '+path
    memory_predecessor((root/MEMORY).read_bytes())
