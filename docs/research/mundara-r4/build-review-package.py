"""Stage retained R4 facts using the existing Researcher and Blueprint contracts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import runpy
import tempfile

HERE = Path(__file__).resolve().parent
UPSTREAM = runpy.run_path(str(HERE.parent / 'mundara-r3/build-review-package.py'))
UKCG = runpy.run_path(str(HERE.parents[2] / 'tools/knowledge-packs/build_uk_government_blueprint_package.py'))


def ledger(name):
    return json.loads((HERE / (name + '.json')).read_text(encoding='utf-8'))


def candidates():
    captures = ledger('source-captures')['sources']
    findings = []

    def retain(record, subject, statement, scope, period, locator, limits, status='reviewed_candidate'):
        revisions = [record['source_revision']]
        if 'supporting_source_revision' in record:
            revisions.append(record['supporting_source_revision'])
        if any(captures[revision]['sha256'] != revision for revision in revisions):
            raise ValueError(f'Invalid capture identity for {record["id"]}')
        findings.append(dict(id=record['id'], subject=subject, statement=statement, scope=scope,
                             period=period, locator=locator, limitations=limits, status=status,
                             source_keys=revisions))

    for row in ledger('agency-foundations'):
        retain(row, row['name'], row['remit'], row['organisation_type'],
               (row['official_updated_at'] or '2026-12-19')[:10], 'GOV.UK Content API organisation; title, description and type; issuer remit where linked',
               'Directory affiliation does not prove legal group, expenditure or purchasing delegation.',
               'unknown' if row['coverage'] == 'affiliation_and_directory_type_only' else 'reviewed_candidate')

    for row in ledger('priority-profiles'):
        retain(row, row['name'], row['statement'], row['scope'], '2025–26 reporting, comparator as stated',
               row['locator'], row['limitation'])
        supporting = row['additional_evidence']
        retain(dict(row, id=row['id'] + '-B'), row['name'], supporting['statement'], supporting['scope'],
               '2025–26 reporting, comparator as stated', supporting['locator'], supporting['limitation'])

    notices = ledger('notice-research')
    for row in notices['procurements']:
        for role in row['roles']:
            retain({'id': role['id'], 'source_revision': row['source_revision']}, row['buyer'],
                   f'Find a Tender names {role["supplier"]} as supplier for {role["scoped_service"]}.',
                   row['ocid'], role['date_signed'][:10],
                   f'Notice {row["notice_id"]}; award {role["award_id"]}; contract {role["contract_id"]}',
                   'Reported scoped role; later amendments, legal identity and continuing delivery require separate evidence.')
    publication_dates = {row['ocid']: row['notice_published'][:10] for row in notices['procurements']}
    for row in notices['investigations']:
        retain(row, row['buyer'], row['evidenced_implication'], row['scope'],
               publication_dates[row['ocid']],
               f'Notice {row["notice_id"]}; tender and award or contract when declared', row['next_check'],
               'attributed_candidate')
    return UPSTREAM['stageable_rows']([dict(sources=captures, findings=findings)], namespace='R4')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    rows = candidates()
    with tempfile.TemporaryDirectory(prefix='r4-build-') as output, tempfile.TemporaryDirectory(prefix='r4-stage-') as data:
        UPSTREAM['build'](args.archive.resolve(), rows, Path(output),
                          package_id='mundara-ukcg-r4-research', enterprise_id=UKCG['DEFAULT_ENTERPRISE_ID'])
        receipt = UPSTREAM['validate'](args.archive.resolve(), len(rows), Path(data))
    print(json.dumps(receipt | {'record_classes': Counter(row['record_class'] for row in rows)}, indent=2))


if __name__ == '__main__':
    main()
