"""Independent Source operation gate, never a lifecycle/rights registry."""
from dataclasses import replace
from datetime import datetime,timedelta,timezone

import pytest

from cios.applications.flora.memory import integration_source_gate as gate

BATCH='a'*64
DEPS=frozenset({('https://example.invalid/first.pdf','b'*64),
                ('https://example.invalid/second.pdf','c'*64)})
NOW=datetime(2026,12,29,12,tzinfo=timezone.utc)


@pytest.fixture
def synthetic():
    return tuple(gate.EffectiveSourceReview(
        url,rev,BATCH,'d'*64,'synthetic-category',gate.REVIEW_USES,gate.PURPOSE,
        gate.AUDIENCE,gate.RETAINED_FORM,True,True,NOW+timedelta(days=1),()) for url,rev in sorted(DEPS))


def test_existing_resolver_is_disabled():
    assert gate.resolve_complete_group(BATCH,DEPS,now=NOW) is None


def test_whole_group_exact_resolved_decisions(synthetic,monkeypatch):
    monkeypatch.setattr(gate,'_resolve_existing_source_owner_reviews',lambda *a:tuple(reversed(synthetic)))
    assert gate.resolve_complete_group(BATCH,DEPS,now=NOW)==synthetic
    assert gate.resolve_complete_group('f'*64,DEPS,now=NOW) is None
    assert gate.resolve_complete_group(BATCH,frozenset({next(iter(DEPS))}),now=NOW) is None


@pytest.mark.parametrize('field,bad',[
    ('url','https://example.invalid/wrong.pdf'),('sha256','f'*64),
    ('batch_sha256','f'*64),('decision_revision',''),('category_id',''),
    ('operations',frozenset({'access'})),('purpose','public_display'),('audience','public'),
    ('retained_form','full_original'),('eligible',False),('current',False),
    ('exceptions',('unresolved_terms',)),('review_until',NOW),
])
def test_one_ineligible_dependency_holds_entire_group(synthetic,monkeypatch,field,bad):
    changed=(synthetic[0],replace(synthetic[1],**{field:bad}))
    monkeypatch.setattr(gate,'_resolve_existing_source_owner_reviews',lambda *a:changed)
    assert gate.resolve_complete_group(BATCH,DEPS,now=NOW) is None


@pytest.mark.parametrize('kind',['partial','duplicate','caller_dict','error'])
def test_ambiguous_missing_or_untrusted_resolution_denied(synthetic,monkeypatch,kind):
    def resolve(*args):
        if kind=='error':
            raise PermissionError('unavailable')
        return {'partial':synthetic[:1],'duplicate':(synthetic[0],synthetic[0]),
                'caller_dict':({'approved':True},{'approved':True})}[kind]
    monkeypatch.setattr(gate,'_resolve_existing_source_owner_reviews',resolve)
    assert gate.resolve_complete_group(BATCH,DEPS,now=NOW) is None
