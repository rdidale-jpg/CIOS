"""Reusable source-owner category applicability, no grants or Source writes.

A standing category can cover many independently verified document revisions.
The source owner still has to establish lawful acquisition, cumulative use and
actual category applicability for every revision. Research manifests, URLs,
public availability and GitHub identity cannot establish any of these.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from collections import Counter, defaultdict
from cios.applications.flora import integration_delivery as d
from cios.applications.flora.research_intelligence import source_import
from .groe_factory_inventory import SECTORS


@dataclass(frozen=True)
class Category:
    category_id: str
    authority_reference: str
    authority_revision: str
    allowed_sectors: tuple
    allowed_publishers: tuple
    allowed_document_categories: tuple
    valid_from: str
    valid_until: str
    # Both existing operation purposes must be independently approved.
    purpose_uses: tuple
    audience: str
    retained_form: str
    lane: str = 'monetary'


@dataclass(frozen=True)
class Acquisition:
    # Existing independent Source-owner decision references; never Dot data.
    sector: str
    url: str
    original_sha256: str
    lawful_acquisition_reference: str
    cumulative_review_reference: str
    category_id: str


def assess(category, acquisition, record, *, current_revisions, now):
    """Prepare an exact operation metadata proposal; never effective authority.

    This is not the protected live Source resolver. Do not write the resulting
    fields, pin a new authority, or use this return value as a grant. An
    existing Source owner must independently activate the bounded category
    and exact owned revision before the real resolver accepts it.
    """
    try:
        d._require(type(category) is Category and type(acquisition) is Acquisition)
        d._require(d._id(category.category_id) and d._id(category.authority_reference)
                   and d._hex(category.authority_revision)
                   and category.category_id==acquisition.category_id
                   and acquisition.sector in SECTORS and acquisition.sector in category.allowed_sectors
                   and record["publisher"] in category.allowed_publishers
                   and record["source_category"] in category.allowed_document_categories
                   and category.lane in ("monetary","structured")
                   and category.audience==d.AUDIENCE
                   and category.retained_form==(d.FACT_RETAINED_FORM if category.lane=="structured" else d.RETAINED_FORM)
                   and d._time(category.valid_from)<=now<d._time(category.valid_until))
        purposes=({d.STAGE_PURPOSE:d.FACT_STAGE_USES,d.CANONICAL_PURPOSE:d.FACT_CANONICAL_USES}
                  if category.lane=="structured" else
                  {d.STAGE_PURPOSE:d.STAGE_USES,d.CANONICAL_PURPOSE:d.CANONICAL_USES})
        d._require(len(category.purpose_uses)==2 and
                   {p:frozenset(u) for p,u in category.purpose_uses}==purposes)
        d._require(d._hex(acquisition.original_sha256) and
                   d._id(acquisition.lawful_acquisition_reference)
                   and d._id(acquisition.cumulative_review_reference)
                   and {h for url,h in current_revisions if url==acquisition.url}=={acquisition.original_sha256}
                   and record["url"]==record["retrieval_url"]==record["document_identity"]["url"]==acquisition.url
                   and record["verification"]=="primary_retrieved"
                   and record["rights"]["basis"]=="ordinary_public_factual_analysis"
                   and source_import.routine_factual_use(record)=="minimal_factual_analysis")
        for ex in record["rights"].get("material_exceptions",[]):
            d._require(not ("bulk_collection" in ex["operations"] and
                (ex.get("applicable") is True or ex.get("concrete_restriction") is True
                 or ex.get("status") in {"restricted","prohibited","revoked","denied"})))
        # Existing decisions and negative metadata are never replaced.
        d._require(("integration_structured_factual_operations" if category.lane=="structured"
                    else "integration_factual_operations") not in record)
        operations={purpose:dict(category_id=category.category_id,authority_reference=category.authority_reference,
            decision_state="proposed",purpose=purpose,audience=category.audience,retained_form=category.retained_form,
            permitted_uses=sorted(uses),valid_from=category.valid_from,valid_until=category.valid_until,exceptions=[])
            for purpose,uses in purposes.items()}
        # Explicit proposed envelope, not an effective Source record.
        return {"status":"proposal_only_requires_existing_source_owner",
                "authority_revision":category.authority_revision,
                "proposed_metadata":dict(authority_revision=category.authority_revision,
                    original_sha256=acquisition.original_sha256,
                    lawful_acquisition_reference=acquisition.lawful_acquisition_reference,
                    cumulative_review_reference=acquisition.cumulative_review_reference,
                    operations=operations,exceptions=[])}
    except (ValueError,KeyError,TypeError,PermissionError,AttributeError,ArithmeticError):
        return {"status":"HOLD"}


def portfolio_worklist(groups, owned_records):
    """Machine worklist: exact revision pairs and existing source records only.

    Deduplicate the same source revision across industries; never infer publisher,
    category or licence from the Dot. No owner is asked to review each claim.
    """
    byurl=defaultdict(list)
    for sector,records in owned_records.items():
        for r in records:
            if isinstance(r.get("url"),str):
                byurl[r["url"]].append((sector,r))
    pairs=defaultdict(set)
    for group in groups:
        if group.lane in ("independent_review","refresh_review"):
            for pair in group.pairs:
                pairs[pair].add(group.sector)
    counts=Counter()
    for pair in pairs:
        candidates=byurl[pair[0]]
        if len(candidates)!=1:
            counts["missing_or_ambiguous_existing_source"]+=1
        elif candidates[0][1].get("integration_factual_operations"):
            counts["existing_decision_requires_effective_recheck"]+=1
        else:
            counts["existing_source_requires_category_and_revision_decision"]+=1
    return {"distinct_pairs":len(pairs),"counts":dict(counts),
            "authority":"no Source admission or effective permission"}
