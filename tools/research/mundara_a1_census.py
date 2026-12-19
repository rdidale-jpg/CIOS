"""Reproduce the A1 cut using only the repository fallback in a clean process."""

import csv
import sys

from cios.applications.flora import mundara_assurance as a, mundara_growth_capture as capture
from cios.applications.flora import mundara_r2 as r2, mundara_suppliers as suppliers
from cios.applications.flora.banking_portfolio import BANKS, GENERATED_DATE
from cios.applications.flora.enterprise_intelligence.opportunity_pipeline import (
    generate_banking_opportunity_pipeline,
)
from cios.applications.flora.research_intelligence import buying_evidence
from cios.applications.flora.research_intelligence.source_lifecycle import lifecycle_path


def census():
    if lifecycle_path().exists() or lifecycle_path().is_symlink() or a.unavailable():
        raise ValueError('Run against the isolated release fallback only')
    populations = a.populations(a.REVIEWED)
    refs, prior = {}, {}
    for industry in capture.DOMAINS:
        data = capture.model.load_assessment(industry)
        claims = {r['id']: r for r in data['claims']}
        for row in data['programmes'] + data['watchlist'] + data['candidates']:
            keys = dict.fromkeys(s for k in row['claim_ids'] for s in claims[k]['source_ids'])
            refs[row['id']] = ' '.join(row.get('programme_ids', []) + row['claim_ids'] + list(keys))
            prior[row['id']] = 'Retained research'
        for item in data['commercial_assessment']['assessments']:
            prior[item['candidate_id']] = (
                'Shortlisted research' if item['shortlisted'] else 'Research candidate'
            )
    for key, row in a.growth.RECORDS.items():
        if row.kind == 'research_support':
            populations.setdefault('Claim support', []).append(
                a.Review(
                    key,
                    row.industry,
                    row.title,
                    a.CONTEXT,
                    'Supports an existing claim only.',
                    'Check subsequent buyer activity.',
                    row.evidence_url,
                    row.published,
                    '',
                    row.organisation,
                    row.original_sha256,
                    row.locator,
                )
            )
            refs[key] = row.claim_id + ' ' + row.assessment_source_id
        else:
            refs[key] = row.source_url
        prior[key] = ' '.join(
            filter(None, [row.kind, row.stage, row.deadline_kind, row.deadline, row.end_date])
        )
    accounts = buying_evidence.accounts({})
    for account in accounts.values():
        for fact in account['trigger_research']['facts']:
            refs[fact['id']] = ' '.join(
                [fact['source_id'], fact['programme_id'] or '', fact['reference_digest']]
            )
            prior[fact['id']] = fact['kind']
    for key, row in BANKS.items():
        for item in row.opportunities:
            populations.setdefault('Banking scenarios', []).append(
                a.Review(
                    item.id,
                    'banking',
                    item.title,
                    a.CONTEXT,
                    'Historical scenario without claim-level buyer scope.',
                    item.next_action,
                    published=GENERATED_DATE,
                    scope=row.name,
                )
            )
    for item in generate_banking_opportunity_pipeline().opportunities:
        populations.setdefault('Banking runtime hypotheses', []).append(
            a.Review(
                item.opportunity_id,
                'banking',
                item.title,
                a.CONTEXT,
                item.confidence_explanation,
                item.recommended_next_action,
                scope=item.participant_type,
            )
        )
        refs[item.opportunity_id] = ' '.join(item.supporting_observation_ids)
        prior[item.opportunity_id] = item.status
    roles = {r[0]: r for r in r2.RELATIONSHIPS}
    for key, targets in r2.RETAINED_PROGRAMMES.items():
        refs[key] = ' '.join(targets)
        populations.setdefault('Technology programme parents', []).append(
            a.Review(
                key,
                'technology',
                key,
                a.CONTEXT if targets else a.HOLD,
                r2.RETAINED_GAPS.get(key, 'Parent coverage only. Related roles may share a programme.'),
                'Validate remaining buyer scope before pursuing.',
            )
        )
    for slug in r2.providers():
        facts = {f['id']: f for f in a.published_evidence(slug, include_r2=True)}
        for key, item in suppliers.available(slug).items():
            sources = [facts[suppliers._claim(i)] for i in item.sources]
            first = sources[0]
            refs[key] = ' '.join(f['id'] + '@' + f['revision'] for f in sources)
            prior[key] = item.archetype
            populations.setdefault('Researched propositions', []).append(
                a.Review(
                    key,
                    'technology',
                    item.name,
                    a.CONTEXT,
                    'Capability only. No seller approval or uncovered work.',
                    item.question,
                    first['url'],
                    first['date'],
                    '',
                    slug,
                    first['revision'],
                    first['locator'],
                )
            )
    for item in populations['Supplier offer checks']:
        role, key = item.key.split('/', 1)
        prior[item.key] = 'Category match' if roles[role][6] == prior[key] else 'Previously missed'
        refs[item.key] = roles[role][4] + ' ' + refs[key]
    for item in populations['Direct supplier hypotheses']:
        refs[item.key] = refs[item.key.split('/', 1)[1]]
    for item in populations['Strategic template checks']:
        slug, key = item.key.split('/', 1)
        dim = buying_evidence.OFFER_DIMENSIONS[key]
        refs[item.key] = ' '.join(
            f['id']
            for f in accounts[slug]['trigger_research']['facts']
            if not f['dimensions'] or dim in f['dimensions']
        )
    from cios.applications.flora import offers

    general = offers.accounts()
    for item in populations['General template checks']:
        slug = item.key.split('/', 1)[0]
        refs['general/' + item.key] = ' '.join(row['claim_id'] for row in general[slug]['lineage'])
    for k, role in roles.items():
        refs[k] = role[4]
        prior[k] = role[5]
    refs['easyjet-channel'] = 'AV-CHAT RCO-EJ-002 capture-easyjet'
    for name, rows in populations.items():
        for row in sorted(rows, key=lambda r: (r.industry, r.key)):
            yield [
                name,
                row.industry,
                row.key,
                prior.get(row.key, name),
                row.disposition,
                row.reason,
                row.test,
                row.scope,
                row.published,
                row.source,
                row.revision,
                row.locator,
                refs.get(('general/' if name == 'General template checks' else '') + row.key, ''),
                row.link,
            ]


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(
        [
            'population',
            'industry',
            'id',
            'previous basis',
            a.VERSION + ' disposition',
            'challenge',
            'next check',
            'scope',
            'published',
            'source',
            'sha256',
            'locator',
            'dependencies',
            'internal path',
        ]
    )
    writer.writerows(census())
