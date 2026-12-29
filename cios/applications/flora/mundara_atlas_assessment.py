"""Read-only owner Atlas over the existing research and Blueprint owners.

Candidate and retained states are separate from eligibility and public
connection. No package is restaged, assessed, admitted or imported here.
"""
from collections import Counter
from datetime import date
from html import escape as e
from hashlib import sha256
import json
from pathlib import Path


def _package_summary(headers):
    from .blueprint_import.registry import BlueprintPackageRegistry
    from .blueprint_import.validator import BlueprintPackageValidator, can_inspect_blueprint_package
    from .blueprint_import.semantic_twin import assemble_semantic_twin
    from .blueprint_import.intelligence_projection import executive_assessments
    from .blueprint_import.research_requirements import research_requirements

    # The owner's global product role does not bypass a package-specific ACL.
    allowed = [p for p in BlueprintPackageRegistry().list() if can_inspect_blueprint_package(headers,p)]
    if not allowed:
        return '<p>No Blueprint candidate packages inspectable in this workspace. This is not a count of all retained research.</p>'
    cards = []
    newest = sorted(allowed,key=lambda p:(p.received_at,p.import_run_id),reverse=True)
    for p in newest[:20]:
        summary = BlueprintPackageValidator().staging_summary(p.import_run_id)
        title=e(str(p.identity.package_id))
        if not summary:
            cards.append(f'<article><h4>{title}</h4><p>Received candidate; staging assessment unavailable.</p></article>')
            continue
        candidates = summary.get('candidates') or []
        twin=assemble_semantic_twin(candidates)
        projections=executive_assessments(twin)
        reqs=research_requirements(twin,projections)
        counts=Counter(str(c.get('validation_status','Unknown')) for c in candidates)
        dimensions=[]
        for projection in projections:
            fields=[r for r in reqs if r.aspect==projection.key]
            names=', '.join(dict.fromkeys(field for r in fields for field in r.missing_fields))
            dimensions.append(
                f'<li><strong>{e(projection.label)}</strong> · {e(projection.completeness_authority)}'
                f'<p>{e(projection.state.replace("_"," "))} · {e(projection.evidence_source)}</p>'
                f'<p>{len(fields)} subject requirement groups with missing/invalid fields. '
                + (e(names) if names else 'No missing source-field group identified; not a pass.')+'</p>'
                + ''.join(f'<p>{e(f)}</p>' for f in projection.deficiencies)+'</li>')
        run=e(p.import_run_id,quote=True)
        cards.append(f'<article><h4>{title}</h4><p>Candidate stage · {len(candidates)} staged records; '
                     +', '.join(f'{e(k)}: {v}' for k,v in sorted(counts.items()))
                     +f'. {len(twin.of_kind("unknown"))} explicit Unknowns; {len(twin.of_kind("contradiction"))} contradictions. '
                     'Validation is not canonical admission or publication.</p>'
                     '<details><summary>Applicable owner schedule and research gaps</summary><ul>'+''.join(dimensions)
                     +f'</ul></details><p><a href="/blueprint-import/{run}/inspect">Inspect candidate and lineage</a> · '
                     f'<a href="/blueprint-import/{run}/review">Review governed disposition</a></p></article>')
    return f'<p>{len(allowed)} inspectable candidate packages; showing up to 20 most recent.</p>'+''.join(cards)


def _integration_review():
    # Immutable repository metadata only; no private inventory lookup. This is
    # intentionally not a live feed or an assessment of any owner's records.
    path = Path(__file__).resolve().parents[3] / 'docs/flora-runtime/groe-li2/review-snapshot.json'
    try:
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != '498297d04f3c012c1f2f4a54529de1e526551be036217f04033c7d2f5ce19d23':
            raise ValueError('Unreviewed snapshot')
        data = json.loads(raw)
        counts = data['counts']
        lanes = counts['lanes']
        rows = ''.join(
            f'<li><strong>{e(c["industry"].title())}</strong> · '
            f'{e(", ".join(c["profiles"]))} · {c["groups"]} candidate groups; {c["field_tracks"]} field tracks.</li>'
            for c in data['cohorts'])
        return ('<section id="li2-integration-review"><h3>Integration review queue</h3>'
                f'<p>Frozen research slice · {e(data["snapshot_date"])} · waves 22–27. '
                f'{counts["groups"]} candidate groups across {counts["profiles"]} enterprise profiles and '
                f'{counts["industries"]} industries; {counts["field_tracks"]} field-gap tracks.</p>'
                '<p>Review only. This is not the full inventory, admission, certification or live coverage.</p>'
                '<ol>'
                f'<li>Explicit exception review · {lanes["exception_review"]}</li>'
                f'<li>Lloyds and easyJet reference twins · {lanes["reference_twin_review"]}</li>'
                f'<li>Other enterprise twins · {lanes["enterprise_review"]}</li>'
                f'<li>Industry review · {lanes["industry_review"]}</li>'
                f'<li>Revalidation-only maintenance · {lanes["maintenance_review"]}</li></ol>'
                '<details><summary>Six industry cohorts</summary><ul>'+rows+'</ul></details></section>')
    except (OSError, ValueError, KeyError, TypeError):
        return '<section id="li2-integration-review"><h3>Integration review queue</h3><p>Reviewed snapshot unavailable. No readiness inferred.</p></section>'


def _incremental_intake():
    # Checked-in research metadata, not live private receipts or admission.
    path = Path(__file__).resolve().parents[3] / 'docs/flora-runtime/groe-li3/intake.json'
    try:
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != '7605d95e50e15a9951566f96e5b22f171ca157f7455b9fdf90ca16f73ee16042':
            raise ValueError('Unreviewed intake')
        data = json.loads(raw)
        counts = data['counts']
        lanes = counts['lanes']
        rows = ''.join(f'<li>{e(k.title())} · {v} groups</li>'
                       for k, v in sorted(counts['industries'].items()))
        return ('<section id="li3-integration-intake"><h3>Integration priorities · waves 22–29</h3>'
                f'<p>{counts["groups"]} retained candidate groups across six industries, '
                f'including {counts["added"]} additional groups from Government and Energy. '
                f'{data["verified_overlap"]} earlier groups verified unchanged.</p>'
                f'<p>{counts["linked_groups"]} groups linked to explicit research worklists; '
                f'{counts["material_linked_groups"]} have proposed material requirement links. '
                'These links are not approved certification atoms or evidence of closure. '
                'Unlinked groups remain for review; no certification denominator established.</p>'
                '<ol>'
                f'<li>Exceptions and conflicting revisions · {lanes["exception_review"]}</li>'
                f'<li>Lloyds and easyJet reference twins · {lanes["reference_twin_review"]}</li>'
                f'<li>Other enterprise twins · {lanes["enterprise_review"]}</li>'
                f'<li>Industry research · {lanes["industry_review"]}</li>'
                f'<li>Revalidation · {lanes["maintenance_review"]}</li></ol>'
                '<p>Rotate industries within each lane; proposed material worklist links first within each enterprise cohort. '
                'Canonical reconciliation requires separate owner-scoped inspection; Source approval, '
                'promotion, publication and certification remain independent decisions.</p>'
                '<details><summary>Retained research by industry</summary><ul>'+rows+'</ul></details></section>')
    except (OSError, ValueError, KeyError, TypeError):
        return '<section id="li3-integration-intake"><h3>Integration priorities</h3><p>Reviewed intake unavailable. No readiness inferred.</p></section>'


def schedule_summary(headers):
    from .mundara_users import owner
    from .research_intelligence import registry, model, understanding, cycle
    from .mundara_experience import _link
    owner(headers)
    sections=[]
    for domain,(industry, slug, route) in registry.DOMAINS.items():
        try:
            data=model.load_assessment(domain)
            review=understanding.load_review(domain)
            today=date.today().isoformat()
            plan=cycle.research_plan(data,today,limit=3)
            report=plan['coverage']
            gaps=report['dossier']
            # The assessment owner supplies exact claim/support state, not a
            # statistical maturity or completeness percentage.
            retained=len(data['claims'])
            candidate=len(review['observations'])
            rows=''.join(
                f'<li><strong>{e(row["label"])}</strong> · {len(row["claim_ids"])} retained scoped claims; '
                f'{len(row["supported_claim_ids"])} passage-supported claims. {e(row["maturity"])}.'
                f'<p>{e("; ".join(row["deficiencies"]))}</p></li>' for row in gaps)
            next_steps=''.join(f'<li><strong>{e(task["title"])}</strong><p>{e(task["question"])}</p>'
                               f'<p>{e(task["closure_test"])}</p></li>' for task in plan['tasks'][:3])
            sections.append(
                f'<article><h4>{e(data["enterprise_name"])} · {e(industry)}</h4>'
                f'<p>Retained overlay: {retained} claims. Understanding review: {candidate} candidate observations. '
                f'{len(review["contradictions"])} registered contradictions. These are not published counts. '
                'No exact identity/claim mapping to published findings is established by this overlay.</p>'
                '<details><summary>Existing High-Fidelity dossier deficiency screen · §5.2</summary><ul>'+rows+'</ul></details>'
                '<details open><summary>Top 3 existing research-plan priorities</summary><ol>'+next_steps+'</ol></details>'
                f'<p>{_link(route,"Open existing research assessment")}</p></article>')
        except (ValueError, KeyError, TypeError, OSError):
            sections.append(f'<article><h4>{e(industry)}</h4><p>Assessment unavailable or unverified. No completeness inferred.</p></article>')
    try:
        packages=_package_summary(headers)
    except (ValueError, KeyError, TypeError, OSError, PermissionError):
        packages='<p>Candidate inspection unavailable. No completeness inferred.</p>'
    return ('<section class="atlas-assessments" id="atlas-schedules"><h2>Research readiness and applicable schedules</h2>'
            '<p>IT-001 / EI-001 / EIF-001 v1 owner results, where supplied. Candidate packages and retained assessment overlays '
            'are separate from the selected public reading projection. Absence of an owner result means unassessed.</p>'
            +_incremental_intake()+'<details><summary>Previous LI-2 review checkpoint</summary>'+_integration_review()+'</details><h3>Retained assessment overlays</h3>'+''.join(sections)
            +'<h3>Authorised Blueprint candidate packages</h3>'+packages+'</section>')
