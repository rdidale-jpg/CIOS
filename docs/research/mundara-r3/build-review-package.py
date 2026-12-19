"""Build and exercise the existing Blueprint staging path for R3 research.

Usage from repository root:
    PYTHONPATH=. python docs/research/mundara-r3/build-review-package.py /tmp/r3-review.zip
"""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

from cios.applications.flora.blueprint_import import (
    BlueprintPackageRegistry,
    BlueprintPackageValidator,
    BlueprintValidationError,
)

HERE = Path(__file__).resolve().parent
PRODUCER = (
    HERE.parents[2]
    / "knowledge-packs/researcher/package-contracts/flora-blueprint-import/build_flora_import.py"
)
SHA256 = re.compile(r"[0-9a-f]{64}")
REVIEWED = {"reviewed_candidate", "attributed_candidate", "unknown", "contradiction"}
CLASSES = {"unknown": "unknown", "contradiction": "contradiction"}


def revision_key(source, namespace="R3"):
    url = urlsplit(source["url"])
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError("Invalid public source URL")
    if not SHA256.fullmatch(source["sha256"]):
        raise ValueError("Source is missing an exact capture hash")
    if datetime.fromisoformat(source["acquired_at"]).utcoffset() is None:
        raise ValueError("Source capture time must include a time zone")
    identity = url._replace(fragment="").geturl() + "\n" + source["sha256"]
    return namespace + "-SRC-" + sha256(identity.encode()).hexdigest()[:24]


def stageable_rows(documents, namespace="R3"):
    sources, findings = {}, {}
    for document in documents:
        identifiers = {}
        for key, source in document["sources"].items():
            revision = revision_key(source, namespace)
            identifiers[key] = revision
            sources.setdefault(revision, source)
        for fact in document["findings"]:
            fact_id = namespace + "-" + fact["id"] if namespace == "R3" else fact["id"]
            if fact_id in findings:
                raise ValueError(f"Duplicate finding identifier {fact_id}")
            if fact["status"] not in REVIEWED:
                raise ValueError(f"Unsupported review status in {fact_id}")
            for field in ("statement", "subject", "locator", "period", "scope", "limitations"):
                if not fact.get(field):
                    raise ValueError(f"{fact_id} lacks {field}")
            refs = list(dict.fromkeys(identifiers[key] for key in fact["source_keys"]))
            if not refs:
                raise ValueError(f"{fact_id} lacks a captured source reference")
            findings[fact_id] = {
                "external_id": fact_id,
                "record_class": CLASSES.get(fact["status"], "evidence"),
                "truth_class": fact["status"],
                "references": refs,
                "payload": dict(
                    fact,
                    source_revision_refs=refs,
                    publication_status="unassessed",
                    identity_binding="requires_existing_target_verification",
                ),
            }

    used = {ref for fact in findings.values() for ref in fact["references"]}
    return [
        {
            "external_id": revision,
            "record_class": "source",
            "truth_class": "package_metadata",
            "payload": {**sources[revision], "lifecycle_status": "unassessed"},
        }
        for revision in sorted(used)
    ] + list(findings.values())


def build(path, rows, folder, *, package_id="mundara-banking-r3-research", enterprise_id="BNK-001"):
    manifest = {
        "schema_version": "1.0",
        "package_id": package_id,
        "package_version": "1.0.0",
        "enterprise_id": enterprise_id,
        "profile_version": "1.0",
        "files": [],
        "record_sets": [
            {"record_class": "evidence", "path": "records.ndjson", "count": len(rows), "required": True}
        ],
    }
    (folder / "blueprint_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "records.ndjson").write_text(
        "".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )
    subprocess.run([sys.executable, str(PRODUCER), str(folder), "--output", str(path)], check=True)


def validate(path, row_count, data_root):
    # Explicitly isolate the validator from any live or operator-selected storage.
    os.environ["FLORA_DATA_DIR"] = str(data_root)
    actor = "r3-isolated-research-validation"
    package = BlueprintPackageRegistry().receive(path.read_bytes(), path.name, actor)
    validator = BlueprintPackageValidator()
    result = validator.validate_and_stage(package.package_ref, actor)
    if (
        result.errors
        or result.warnings
        or result.records_accepted_into_staging != row_count
        or result.canonical_mutations
    ):
        raise ValueError(result.to_dict())
    duplicate = BlueprintPackageRegistry().receive(path.read_bytes(), path.name, actor)
    retry = validator.validate_and_stage(duplicate.package_ref, actor)
    staged = validator.staging_summary(package.import_run_id)["candidates"]
    if (duplicate.package_ref != package.package_ref or retry.canonical_mutations
            or len(staged) != row_count or len({row["candidate_record_id"] for row in staged}) != row_count):
        raise ValueError("Repeated staging changed the package identity or candidate cardinality")
    try:
        validator.validate_and_stage(package.package_ref, actor, {})
    except BlueprintValidationError:
        pass
    else:
        raise ValueError("Unauthenticated Blueprint inspection was accepted")
    with ZipFile(path) as archive:
        checksums = {name: sha256(archive.read(name)).hexdigest() for name in archive.namelist()}
    return {
        "archive_sha256": sha256(path.read_bytes()).hexdigest(),
        "members": checksums,
        "accepted_into_isolated_staging": result.records_accepted_into_staging,
        "canonical_mutations": result.canonical_mutations,
        "anonymous_inspection": "denied",
        "repeat_receipt_and_staging": "same package and candidate count",
        "warnings": result.warnings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--input", type=Path, nargs="+", help="Build a standalone R3.1 delta")
    args = parser.parse_args()
    files = args.input or sorted((HERE / "package-inputs").glob("*.json"))
    package_id = "mundara-banking-r31-research" if args.input else "mundara-banking-r3-research"
    rows = stageable_rows([json.loads(path.read_text(encoding="utf-8")) for path in files])
    if not rows:
        raise ValueError("No reviewed research candidates selected")
    with TemporaryDirectory(prefix="r3-build-") as build_root, TemporaryDirectory(prefix="r3-stage-") as data:
        build(args.archive.resolve(), rows, Path(build_root), package_id=package_id)
        result = validate(args.archive.resolve(), len(rows), Path(data))
    print(json.dumps(result | {"record_classes": Counter(row["record_class"] for row in rows)}, indent=2))


if __name__ == "__main__":
    main()
