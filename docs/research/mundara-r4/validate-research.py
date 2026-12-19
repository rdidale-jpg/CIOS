"""Validate the retained R4 research and, optionally, the original private captures."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / (name + '.json')).read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', type=Path, help='Local directory of original bytes named by SHA-256')
    args = parser.parse_args()
    profiles = load('priority-profiles')
    bodies = load('agency-foundations')
    original = load('source-captures')
    captures = original['sources']
    research = load('notice-research')
    notices = {row['ocid']: row for row in research['procurements']}
    roles = {role['id']: (row, role) for row in notices.values() for role in row['roles']}
    investigations = research['investigations']
    assert len(profiles) == len({p['id'] for p in profiles}) == 20
    assert len(bodies) == len({b['name'] for b in bodies}) == 93
    assert len({row['publisher_content_id'] for row in bodies}) == 93
    assert len(notices) == len(research['procurements'])
    assert len(roles) == sum(len(row['roles']) for row in notices.values())
    assert all(row['source_revision'] in captures for row in [*profiles, *bodies, *notices.values()])
    assert all(row.get('supporting_source_revision', row['source_revision']) in captures for row in bodies)
    assert all(p['additional_evidence']['locator'] and p['identity_boundary'] for p in profiles)
    assert all(role['date_signed'] and role['kind'] == 'signed_contract_role' and role['contract_id']
               for _, role in roles.values())
    assert len(investigations) == len({row['ocid'] for row in investigations})
    assert all(row['pipeline_eligible'] is False and row['next_check'] and row['evidenced_implication']
               and row['state'] in {'allocated_work', 'emerging_demand', 'renewal_watch'}
               and all(roles[role][0]['ocid'] == row['ocid'] for role in row['related_roles'])
               and row['source_revision'] == notices[row['ocid']]['source_revision']
               for row in investigations)
    assert all(key == row['sha256'] and re.fullmatch(r'[a-f0-9]{64}', key)
               for key, row in captures.items())
    if args.captures:
        def body(key, row):
            raw = (args.captures / key).read_bytes()
            assert len(raw) == row['bytes'] and sha256(raw).hexdigest() == key
            return raw

        body(original['directory']['sha256'], original['directory'])
        for key, row in captures.items():
            body(key, row)
        for row in notices.values():
            key = row['source_revision']
            release, = [r for r in json.loads(body(key, captures[key]))['releases']
                        if r['ocid'] == row['ocid'] and r['id'] == row['notice_id']]
            assert release['buyer']['name'] == row['buyer']
            awards = {a['id']: a for a in release.get('awards', [])}
            contracts = {c['id']: c for c in release.get('contracts', [])}
            for role in row['roles']:
                assert {'id': role['supplier_id'], 'name': role['supplier']} in awards[role['award_id']]['suppliers']
                contract = contracts[role['contract_id']]
                assert contract['awardID'] == role['award_id'] and contract['dateSigned'] == role['date_signed']
        for row in bodies:
            key = row['source_revision']
            source = json.loads(body(key, captures[key]))
            assert source['content_id'] == row['publisher_content_id'] and source['title'] == row['official_title']

    print(json.dumps({
        'priority_profiles': len(profiles),
        'annual_report_observations': len(profiles) * 2,
        'agency_directory_records': len(bodies),
        'agency_coverage': Counter(row['coverage'] for row in bodies),
        'signed_contract_roles': len(roles),
        'buyer_labels_with_roles': len({row['buyer'].casefold() for row, _ in roles.values()}),
        'distinct_buyer_supplier_notice_id_pairs': len({(row['buyer_notice_id'], role['supplier_id'])
                                                       for row, role in roles.values()}),
        'investigations': Counter(row['state'] for row in investigations),
        'retained_source_captures': len(captures),
        'original_bytes_verified': len(captures) + 1 if args.captures else 'skipped',
    }, indent=2))


if __name__ == '__main__':
    main()
