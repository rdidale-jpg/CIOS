"""Research-transport metadata preflight, not a Groe identity resolver.

Run against a provider-returned repository/PR snapshot. A serialized copy of
metadata is not proof of authentication; a caller cannot obtain any authority
by passing it here. Passing this gate only selects an immutable research
candidate for additional independent checks, never reads private Groe data.
"""
import re

REPOSITORY_ID = '1283098632'
REPOSITORY = 'rdidale-jpg/CIOS'
RESEARCH_PR = 809
COMMIT = re.compile(r'[0-9a-f]{40}')


def preflight(repository, pr, reviewed_checkpoint):
    """Reject moving heads, wrong repository, fork, or released research."""
    blockers = []
    if (str(repository.get('id')) != REPOSITORY_ID or
            repository.get('repository_full_name') != REPOSITORY or
            repository.get('default_branch') != 'main'):
        blockers.append('wrong_research_repository')
    if (pr.get('number') != RESEARCH_PR or
            str(pr.get('head_repo_id')) != REPOSITORY_ID or
            pr.get('head_repo_full_name') != REPOSITORY):
        blockers.append('wrong_research_pr_or_head_repository')
    if pr.get('state') != 'open' or pr.get('draft') is not True or pr.get('merged') is not False:
        blockers.append('research_no_longer_unmerged_draft')
    if pr.get('base') != 'main':
        blockers.append('wrong_research_base_branch')
    head = pr.get('head_sha')
    if (not isinstance(reviewed_checkpoint, str) or not COMMIT.fullmatch(reviewed_checkpoint)
            or not isinstance(head, str) or not COMMIT.fullmatch(head) or head != reviewed_checkpoint):
        blockers.append('research_head_not_exact_reviewed_checkpoint')
    return {
        'scope':'research_transport_metadata_only',
        'repository':REPOSITORY,'research_pr':RESEARCH_PR,
        'reviewed_checkpoint':reviewed_checkpoint,'observed_head':head,
        'status':'hold' if blockers else 'candidate_checkpoint_match_only',
        'blockers':blockers,
        # These are deliberately never set True: even authenticated GitHub
        # metadata and exact candidate identity are not Groe authorization.
        'dot_identity_verified':False,'groe_delegation_verified':False,
        'private_resource_access_allowed':False,'source_approval':False,
        'canonical_admission_allowed':False,'merge_allowed':False,
    }
