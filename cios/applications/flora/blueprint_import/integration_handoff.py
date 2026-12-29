"""Private LI-5 handoff to the existing Blueprint receive/validate owners.

An external Dot submits public candidate research; the trusted server must
resolve the immutable reviewed group and independently permitted staging use.
The adapter is deliberately unavailable until that existing transport and
Source-owner decision are operational. Never accept a caller-supplied ZIP,
claims, source decision or owner identity.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import sqlite3
from io import BytesIO
import zipfile

from . import automatic_promotion as auto
from .archive import inspect_zip_inventory
from .manifest import read_identity
from .registry import BlueprintPackageRegistry
from .validator import BlueprintPackageValidator
from .candidates import CandidateStagingRepository
from .lifecycle import ImportLifecycleService
from .models import PackageReceiptError
from ..protected_storage import ProtectedJournal
from ..security_store import SecurityStore
from ..storage import data_path
from ..research_intelligence.source_lifecycle import current_revisions

STAGING_PURPOSE='owner_scoped_minimal_factual_candidate_staging'


@dataclass(frozen=True)
class ReviewedCandidateArchive:
    checkpoint: str
    group_id: str
    group_sha256: str
    archive_sha256: str
    content: bytes
    owner_id: str
    workspace_id: str
    enterprise_id: str
    dependencies: frozenset[tuple[str,str]]
    claim_fingerprints: frozenset[str]
    source_decision_revision: str
    purpose: str
    complete_group: bool
    expires_at: datetime


def _resolve_existing_reviewed_handoff(checkpoint,group_id,record):
    """HOLD: no established authenticated server transport/Source adapter."""
    return None


def _resolve(checkpoint,group_id,record):
    batch=_resolve_existing_reviewed_handoff(checkpoint,group_id,record)
    if (not isinstance(batch,ReviewedCandidateArchive) or batch.checkpoint!=checkpoint or batch.group_id!=group_id
        or (batch.owner_id,batch.workspace_id,batch.enterprise_id)!=(record.owner_account,record.workspace_id,record.enterprise_id)
        or batch.purpose!=STAGING_PURPOSE or batch.complete_group is not True
        or not auto.HEX.fullmatch(batch.group_sha256) or not auto.HEX.fullmatch(batch.source_decision_revision)
        or not isinstance(batch.content,bytes) or not 0<len(batch.content)<=auto.MAX_PACKET_BYTES
        or sha256(batch.content).hexdigest()!=batch.archive_sha256
        or not isinstance(batch.dependencies,frozenset) or not batch.dependencies
        or not isinstance(batch.claim_fingerprints,frozenset) or not batch.claim_fingerprints
        or len(batch.claim_fingerprints)>auto.MAX_ATOMS or
        not all(isinstance(h,str) and auto.HEX.fullmatch(h) for h in batch.claim_fingerprints)
        or batch.expires_at.tzinfo is None or batch.expires_at<=datetime.now(timezone.utc)):
        raise auto.AdmissionHold('hold_verified_research_handoff_or_source_staging_use')
    revisions=current_revisions()
    if any({r for u,r in revisions if u==url}!={rev} for url,rev in batch.dependencies):
        raise auto.AdmissionHold('hold_exact_owned_source_revision')
    with zipfile.ZipFile(BytesIO(batch.content)) as archive:
        members=archive.infolist()
        if len(members)>8 or sum(m.file_size for m in members)>auto.MAX_PACKET_BYTES:
            raise auto.AdmissionHold('hold_bounded_candidate_archive')
    inventory=inspect_zip_inventory(batch.content)
    if len(inventory)>8 or sum(x.size_bytes for x in inventory)>auto.MAX_PACKET_BYTES or len({x.path for x in inventory})!=len(inventory):
        raise auto.AdmissionHold('hold_bounded_candidate_archive')
    if read_identity(batch.content).enterprise_id!=record.enterprise_id:
        raise auto.AdmissionHold('hold_candidate_archive_owner')
    return batch


def _verified_packet(batch,record,axes,max_atoms,package,rows):
    if (package.package_sha256!=batch.archive_sha256 or package.workspace_id!=record.workspace_id
            or package.identity.enterprise_id!=record.enterprise_id):
        raise auto.AdmissionHold('hold_candidate_archive_owner')
    packet=auto._packet(package,rows,record,axes,max_atoms)
    _,deps,claims,evidence,*_=packet
    if (frozenset(deps)!=batch.dependencies or frozenset(claims)!=batch.claim_fingerprints or
        any((e['dot_lineage']['dot_checkpoint'],e['dot_lineage']['dot_group_id'],e['dot_lineage']['dot_group_sha256'])!=
            (batch.checkpoint,batch.group_id,batch.group_sha256) for e in evidence.values())):
        raise auto.AdmissionHold('hold_incomplete_or_changed_reviewed_group')
    return packet


def stage_reviewed_group(credential,checkpoint,group_id):
    """Stage exactly one independently resolved, authorised candidate group.

    No canonical reads or writes here. The existing registry and validator
    receive the owned, exact archive inside the same recoverable authority
    boundary. A held admission remains available for ordinary exception review.
    """
    if not isinstance(checkpoint,str) or not auto.COMMIT.fullmatch(checkpoint) or not auto._id(group_id):
        raise PermissionError(auto.DENIED)
    store=SecurityStore();registry=BlueprintPackageRegistry();staging=CandidateStagingRepository()
    try:
        with store.transaction() as db:
            g,record,axes=auto._authority(db,credential)
            batch=_resolve(checkpoint,group_id,record)
            ref='bpi-pkg-'+batch.archive_sha256[:16]
            existing=registry.get(ref)
            if existing:
                if existing.package_sha256!=batch.archive_sha256 or existing.workspace_id!=record.workspace_id or existing.identity.enterprise_id!=record.enterprise_id:
                    raise auto.AdmissionHold('hold_candidate_archive_owner')
                if sha256(data_path(existing.archive_path).read_bytes()).hexdigest()!=batch.archive_sha256:
                    raise auto.AdmissionHold('hold_archive_checksum')
                ImportLifecycleService().assert_active(existing.import_run_id)
                rows=staging.list_candidates(existing.import_run_id)
                if rows:
                    _verified_packet(batch,record,axes,g['max_atoms'],existing,rows)
                    return {'status':'staged_repeat_no_change','import_run_id':existing.import_run_id}
            ProtectedJournal(store).begin(db)
            pkg=existing or registry.receive(batch.content,'integration-candidate.zip',g['actor_id'],record.workspace_id)
            if pkg.package_sha256!=batch.archive_sha256 or pkg.workspace_id!=record.workspace_id or pkg.identity.enterprise_id!=record.enterprise_id:
                raise auto.AdmissionHold('hold_candidate_archive_owner')
            # Existing internal server validation owner, invoked only after
            # exact authority and Source staging-use resolution; no impersonation.
            result=BlueprintPackageValidator(registry=registry,staging=staging).validate_and_stage(pkg.package_ref,g['actor_id'])
            if result.errors or result.warnings or result.canonical_mutations:
                raise auto.AdmissionHold('hold_blueprint_validation')
            rows=staging.list_candidates(pkg.import_run_id)
            _verified_packet(batch,record,axes,g['max_atoms'],pkg,rows)
            g2,r2,_=auto._authority(db,credential)
            if dict(g2)!=dict(g) or r2!=record or _resolve(checkpoint,group_id,r2)!=batch:
                raise auto.AdmissionHold('hold_handoff_authority_changed')
            store.audit(db,'integration_candidate_staged',policy_id=g['policy_id'],actor_id=g['actor_id'],
                checkpoint=checkpoint,group_id=group_id,group_sha256=batch.group_sha256,
                archive_sha256=batch.archive_sha256,source_decision_revision=batch.source_decision_revision,
                import_run_id=pkg.import_run_id,workspace_id=record.workspace_id,enterprise_id=record.enterprise_id)
            return {'status':'staged','import_run_id':pkg.import_run_id}
    except auto.AdmissionHold as exc:
        return {'status':str(exc),'canonical_mutations':0}
    except (PermissionError,PackageReceiptError,OSError,ValueError,TypeError,KeyError,AttributeError,ArithmeticError,sqlite3.Error,zipfile.BadZipFile):
        raise PermissionError(auto.DENIED) from None


def run_reviewed_group(credential,checkpoint,group_id):
    """Candidate staging followed by independent canonical gate; no scheduler."""
    stage=stage_reviewed_group(credential,checkpoint,group_id)
    if stage['status'] not in {'staged','staged_repeat_no_change'}:
        return stage
    # Separate protected transaction: a Source/novelty HOLD retains the
    # validated candidate, not a partially promoted canonical record.
    return auto.run_standing_admission(credential,stage['import_run_id'])
