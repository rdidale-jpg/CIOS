"""Trusted data-only intake for the living research portfolio.

The research branch is never checked out or executed. The immutable reviewed
checkpoint is an ancestry anchor, not a permanently frozen research queue.
A subsequent research wave must be a linear append-only change within the
existing research directory. A run's complete set of observation and Source
manifest files is frozen at its introduction commit so an older group does
not acquire a new proof/archive identity simply because another wave lands.

No Source, semantic, private-scope, policy, signature or promotion authority
is derived here. A trustworthy feed is only the input to independent review.
"""
from collections import Counter
from dataclasses import dataclass
import os
import re
import subprocess

from . import groe_factory_inventory as inv

ANCHOR = "cf9dee44799ca6852ea03cca62307b4ecbb2dbbe"
REPOSITORY = "https://github.com/rdidale-jpg/CIOS.git"
BRANCH = "refs/heads/codex/mundara-dot-pilot-20261227"
SHA = re.compile(r"[0-9a-f]{40}")
FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:json|md)")
REGISTER = frozenset({"README.md", "wave-register.json"})
MAX_COMMITS = 500
MAX_FILES_PER_COMMIT = 200
MAX_INPUT_BYTES = 8_000_000
FETCH_BATCH = 256
MAX_BLOBS = MAX_COMMITS * MAX_FILES_PER_COMMIT + 10_000


class FeedHold(ValueError):
    """Unexpected identity, history, input or race: do not submit anything."""


def require(ok):
    if not ok:
        raise FeedHold("Living research feed held")


def git(*args, cwd=None, input=None, env=None):
    try:
        return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.DEVNULL,
                                       timeout=120, input=input, env=env)
    except (OSError, subprocess.SubprocessError):
        raise FeedHold("Living research feed held") from None


def _sha(value):
    require(isinstance(value, str) and SHA.fullmatch(value) is not None)
    return value


def _remote_head(cwd=None):
    rows = git("ls-remote", "--exit-code", "--refs", REPOSITORY, BRANCH, cwd=cwd).decode("ascii").splitlines()
    require(len(rows) == 1)
    value, ref = rows[0].split("\t")
    require(ref == BRANCH)
    return _sha(value)


def fetch_head(cwd=None):
    """Fetch only the fixed repository/ref, with race checks; never checkout."""
    before = _remote_head(cwd)
    git("fetch", "--no-tags", "--no-recurse-submodules", "--filter=blob:none",
        REPOSITORY, BRANCH, cwd=cwd)
    fetched = _sha(git("rev-parse", "--verify", "FETCH_HEAD^{commit}", cwd=cwd).decode("ascii").strip())
    require(before == fetched == _remote_head(cwd))
    return fetched


def _regular_name(path):
    require(path.startswith(inv.ROOT))
    name = path[len(inv.ROOT):]
    require(FILENAME.fullmatch(name) is not None and ".." not in name)
    return name


def _run_key(path):
    # The existing inventory binds Source and observation artifacts by run.
    name = _regular_name(path)
    if not name.endswith(("-observations.json", "source-manifest.json", "retained-manifest.json")):
        return None
    match = inv.RUN.match(name)
    require(match is not None and match[2] in inv.SECTORS)
    return int(match[1]), match[2]


def _tree(anchor, cwd):
    data = git("ls-tree", "-r", "-z", anchor, "--", inv.ROOT, cwd=cwd)
    for entry in data.split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, blob = meta.decode("ascii").split()
        path = path.decode("utf-8")
        # Anchor contains historical retained files as well as canonical runs;
        # existing inventory handles those. Never interpret executable files.
        require(mode == "100644" and kind == "blob" and SHA.fullmatch(blob) is not None)
        yield path


def _delta(parent, commit, cwd):
    raw = git("diff-tree", "--no-commit-id", "--no-renames", "--raw", "-r", "-z",
              parent, commit, cwd=cwd)
    entries = raw.split(b"\0")
    require(entries[-1] == b"" and (len(entries)-1) % 2 == 0)
    require((len(entries)-1)//2 <= MAX_FILES_PER_COMMIT)
    for index in range(0, len(entries)-1, 2):
        meta, path = entries[index:index+2]
        old_mode, mode, old_blob, blob, status = meta.decode("ascii").split()
        path = path.decode("utf-8")
        name = _regular_name(path)
        require(old_mode.startswith(":") and mode == "100644" and SHA.fullmatch(blob) is not None)
        require((status == "A" and old_mode == ":000000") or
                (status == "M" and old_mode == ":100644" and name in REGISTER))
        yield path, status, blob


def _checkpoint_blobs(head, cwd):
    # Only the exact input documents the immutable inventory will read.
    for entry in git("ls-tree", "-r", "-z", head, "--", inv.ROOT, cwd=cwd).split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = path.decode("utf-8")
        if path.endswith(("-observations.json", "source-manifest.json", "retained-manifest.json")):
            require(path.startswith(inv.ROOT) and mode in ("100644", "100755")
                    and kind == "blob" and SHA.fullmatch(oid) is not None)
            yield oid


def _blob_status(ids, cwd):
    # Never trigger a hidden per-object promisor fetch. Each line must name
    # the requested object, and every present object must be an 8MB-bounded
    # blob. Git checks object identity before storing fetched bytes.
    if not ids:
        return []
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
    raw = ("\n".join(ids)+"\n").encode("ascii")
    lines = git("cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                cwd=cwd, input=raw, env=env).decode("ascii").splitlines()
    require(len(lines)==len(ids))
    missing=[]
    for expected,line in zip(ids,lines):
        parts=line.split()
        require(parts and parts[0]==expected)
        if parts==[expected,"missing"]:
            missing.append(expected)
        else:
            require(len(parts)==3 and parts[1]=="blob" and parts[2].isdigit()
                    and 0<int(parts[2])<=MAX_INPUT_BYTES)
    return missing


def _prefetch_blobs(oids, cwd):
    ids=sorted(set(oids))
    require(len(ids)<=MAX_BLOBS and all(SHA.fullmatch(x) for x in ids))
    missing=_blob_status(ids,cwd)
    if not missing:
        return
    # Fixed canonical origin, no caller-selected remote, ref or executable
    # research input. Fetch object IDs already validated from exact trees;
    # never change FETCH_HEAD, refs, checked-out files or the trust anchor.
    require(git("remote","get-url","origin",cwd=cwd).decode().strip()==REPOSITORY)
    require(git("config","--get","remote.origin.promisor",cwd=cwd).decode().strip()=="true")
    for offset in range(0,len(missing),FETCH_BATCH):
        batch=missing[offset:offset+FETCH_BATCH]
        git("-c","fetch.negotiationAlgorithm=noop","-c","protocol.version=2",
            "fetch","--no-tags","--no-recurse-submodules","--no-write-fetch-head",
            "--no-auto-gc","--filter=blob:none","--stdin","origin",
            cwd=cwd,input=("\n".join(batch)+"\n").encode("ascii"))
        require(not _blob_status(batch,cwd))
    require(not _blob_status(ids,cwd))


@dataclass(frozen=True)
class ResearchFeed:
    head: str
    run_origins: dict
    held_runs: frozenset
    added_files: int
    commits: int

    def origin(self, group):
        key = (group.run, group.sector)
        if key in self.held_runs or key not in self.run_origins:
            raise FeedHold("Research run changed after its initial complete handoff")
        return self.run_origins[key]


def inspect(head, *, anchor=ANCHOR, cwd=None):
    """Audit every parent-to-child change, not just the final tree diff.

    An amendment/deletion of content or a different history stops the entire
    feed. A new artifact for a previously introduced run is held at run
    level, preserving independent progress and immutable replay elsewhere.
    """
    head, anchor = _sha(head), _sha(anchor)
    require(git("rev-parse", "--verify", anchor+"^{commit}", cwd=cwd).decode().strip() == anchor)
    require(git("rev-parse", "--verify", head+"^{commit}", cwd=cwd).decode().strip() == head)
    git("merge-base", "--is-ancestor", anchor, head, cwd=cwd)
    rows = git("rev-list", "--reverse", "--parents", "--max-count="+str(MAX_COMMITS+1),
               anchor+".."+head, cwd=cwd).decode("ascii").splitlines()
    require(len(rows) <= MAX_COMMITS)
    origins, held = {}, set()
    for path in _tree(anchor, cwd):
        name = path.removeprefix(inv.ROOT)
        if name.endswith(("-observations.json", "source-manifest.json", "retained-manifest.json")):
            match = inv.RUN.match(name.rsplit("/", 1)[-1])
            if match and match[2] in inv.SECTORS:
                origins[(int(match[1]), match[2])] = anchor
    parent = anchor
    additions = 0
    validated_blobs = set()
    for row in rows:
        parts = row.split()
        require(len(parts) == 2 and parts[1] == parent)
        commit = _sha(parts[0])
        new_keys = set()
        for path, status, blob in _delta(parent, commit, cwd):
            validated_blobs.add(blob)
            if status == "A":
                additions += 1
                key = _run_key(path)
                if key is not None:
                    new_keys.add(key)
        for key in new_keys:
            if key in origins:
                held.add(key)
            else:
                origins[key] = commit
        parent = commit
    require(parent == head)
    # All history/path/ancestry checks above precede object retrieval. Even
    # historical superseded blobs and anchor-era checkpoint docs are checked.
    _prefetch_blobs(validated_blobs | set(_checkpoint_blobs(head,cwd)),cwd)
    return ResearchFeed(head, origins, frozenset(held), additions, len(rows))


def route(feed, groups):
    """Map reviewable groups to stable origins; no private data or claims."""
    origins, counts = {}, Counter()
    for group in groups:
        if group.lane != "independent_review":
            continue
        try:
            origins[group.digest] = feed.origin(group)
            counts[group.sector] += 1
        except FeedHold:
            counts["amended_run_hold"] += 1
    return origins, dict(counts)


def main():
    import argparse, json
    parser = argparse.ArgumentParser()
    parser.add_argument("--inspect-commit")
    args = parser.parse_args()
    try:
        head = args.inspect_commit or fetch_head()
        feed = inspect(head)
        groups, unresolved = inv.inventory(inv.read_checkpoint(head))
        require(not unresolved)
        origins, counts = route(feed, groups)
        print(json.dumps({"head": head, "anchor": ANCHOR,
                          "new_commits": feed.commits, "added_files": feed.added_files,
                          "candidate_groups": len(groups), "reviewable_with_stable_origin": len(origins),
                          "routing": counts, "held_runs": len(feed.held_runs),
                          "authority": "read_only_candidate_feed", "canonical_mutations": 0}, sort_keys=True))
    except (ValueError, UnicodeError, OSError):
        raise SystemExit("Living research feed held; no delivery") from None


if __name__ == "__main__":
    main()
