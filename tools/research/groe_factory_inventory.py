"""Read-only, checkpoint-pinned research inventory. No authority or writer here."""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
import hashlib
import json
import re
import subprocess
from urllib.parse import urlsplit

ROOT = "docs/research/mundara-dot-pilot-20261227/"
SECTORS = ("banking", "aviation", "government", "energy", "technology", "telecommunications")
RUN = re.compile(r"^\d{4}-\d{2}-\d{2}-(?:run|wave)-(\d+)-([a-z]+)-")
SHA = re.compile(r"^[a-f0-9]{64}$")
LISTS = ("records", "observations", "groups")
PAIR_LISTS = ("sources", "source_identity_records", "exact_revision_pairs",
              "exact_source_revisions", "deduplicated_exact_revision_pairs")
FACTS = frozenset(x.replace("_", " ") for x in (
    "reported fact", "factual observation", "reported factual candidate",
    "publisher-reported factual observation", "source-attributed factual observation",
    "factual observation candidate", "factual observation from primary disclosure",
    "reported factual observation from primary original", "publisher-reported fact (candidate)",
    "new original factual observation", "attributed reported fact", "direct factual observation",
    "primary factual observation candidate", "fact attributed to issuer or regulator",
    "reported primary factual observation", "factual observation of published evidence",
    "fact / sourced observation", "attributed factual observation candidate",
    "reported fact / primary statistical observation", "verified factual candidate"))
NEW = re.compile(r"^(?:new_candidate(?:_not_admitted|_vs_retained_inventory|_vs_prior_wave\d+_and_retained_inventory|_vs_prior_wave\d+_and_run\d+|_vs_reviewed_retained_and_calibration|_field_on_reused_original)?|new_element|new_industry_context_not_admitted)$")


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def first(row, *keys):
    for key in keys:
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def exact_pair(row):
    urls = {row[k] for k in ("exact_original_url", "original_url", "original_locator",
                            "requested_url") if isinstance(row.get(k), str)}
    if not urls and isinstance(row.get("url"), str):
        urls.add(row["url"])
    hashes = {row[k] for k in ("sha256", "original_sha256", "exact_sha256",
                              "original_bytes_sha256") if isinstance(row.get(k), str)}
    if len(urls) != 1 or len(hashes) != 1:
        return None
    url, digest = next(iter(urls)), next(iter(hashes))
    try:
        u = urlsplit(url)
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.fragment or not SHA.fullmatch(digest):
            return None
    except ValueError:
        return None
    return url, digest


def aliases(row):
    out = {first(row, "source_id", "id", "source_identity", "revision_key")}
    for name in ("source_ids", "aliases", "source_aliases"):
        members = row.get(name, [])
        if not isinstance(members, list):
            continue
        for member in members:
            if isinstance(member, str):
                out.add(member)
            elif isinstance(member, dict):
                out.add(first(member, "source_alias", "source_id", "id"))
                meta = member.get("metadata")
                if isinstance(meta, dict):
                    out.add(first(meta, "source_id", "id"))
    return out - {""}


def pair_index(documents):
    index = defaultdict(set)
    maps = []
    for doc in documents:
        for key in PAIR_LISTS:
            rows = doc.get(key, [])
            if not isinstance(rows, list):
                continue
            for row in rows:
                if not isinstance(row, dict):
                    continue
                pair = exact_pair(row)
                if pair is not None:
                    for alias in aliases(row):
                        index[alias].add(pair)
        m = doc.get("source_alias_to_identity")
        if isinstance(m, dict):
            maps.append(m)
    for mapping in maps:
        for alias, identity in mapping.items():
            if isinstance(identity, str):
                index[alias].update(index.get(identity, ()))
    return index


@dataclass(frozen=True)
class Group:
    id: str
    sector: str
    subject: str
    field: str
    run: int
    path: str
    digest: str
    lane: str
    reason: str
    pairs: tuple
    priority: int


def assess(row, doc, index, path, run, sector):
    gid = first(row, "id", "observation_id", "group_id")
    subject = first(row, "enterprise", "subject", "profile", "entity", "profile_key") or first(doc, "enterprise", "strand") or "(unresolved subject)"
    field = first(row, "field", "domain") or "/".join(str(x) for x in row.get("field_domains", []) if isinstance(x, str)) or "(unresolved field)"
    industry = "industry" in path.rsplit("/", 1)[-1].removesuffix("-observations.json").split("-")
    refs = row.get("source_refs")
    if refs is None and first(row, "source_id"):
        refs = [row]
    locs = {}
    if isinstance(row.get("source_locators"), list):
        for loc in row["source_locators"]:
            if isinstance(loc, dict):
                locs[first(loc, "source_id", "id")] = first(loc, "section", "locator", "location")
    pairs, ok = set(), isinstance(refs, list) and bool(refs)
    for ref in refs if isinstance(refs, list) else []:
        if isinstance(ref, str):
            ref = {"source_id": ref, "locator": locs.get(ref, "")}
        if not isinstance(ref, dict):
            ok = False
            continue
        alias = first(ref, "source_id", "source_alias", "id")
        matches = index.get(alias, set())
        inline = exact_pair(ref)
        locator = first(ref, "locator", "location", "section") or locs.get(alias, "")
        # Inline evidence is never sufficient alone; ambiguity stays held.
        has_inline_hash = any(k in ref for k in ("sha256", "original_sha256", "exact_sha256", "original_bytes_sha256"))
        if len(matches) != 1 or not locator or (has_inline_hash and inline is None) or (inline and inline not in matches):
            ok = False
            continue
        pair = next(iter(matches))
        url = first(ref, "exact_original_url", "original_url", "original_locator", "requested_url")
        if url and url != pair[0]:
            ok = False
        else:
            pairs.add(pair)
    classification = first(row, "classification", "evidence_kind").lower().replace("_", " ")
    novelty = first(row, "novelty", "newness", "disposition", "group_disposition").lower()
    if not gid:
        lane, reason = "hold", "missing_group_id"
    elif not ok:
        lane, reason = "hold", "unresolved_complete_source_linkage"
    elif "revalidat" in novelty and not novelty.startswith("mixed"):
        lane, reason = "refresh_review", "check_retained_revision"
    elif classification not in FACTS or not NEW.fullmatch(novelty):
        lane, reason = "hold", "mixed_or_unclassified_candidate"
    else:
        lane, reason = "independent_review", "not_verified_or_authorised"
    # Priority is research routing only, not a certification claim.
    priority = 1 if industry else 0
    if lane == "refresh_review":
        priority = 2
    if lane == "hold":
        priority = 3
    return Group(gid, sector, subject, field, run, path, canonical_digest(row),
                 lane, reason, tuple(sorted(pairs)), priority)


def inventory(documents):
    byrun = defaultdict(list)
    unresolved = []
    for path, doc in documents.items():
        m = RUN.match(path.rsplit("/", 1)[-1])
        if m and m[2] in SECTORS:
            byrun[(int(m[1]), m[2])].append((path, doc))
        elif path.endswith("-observations.json"):
            unresolved.append(path)
    groups = []
    for (run, sector), docs in sorted(byrun.items()):
        # Only manifest and observation files are accepted; no delta is a second admission.
        manifest_docs = [doc for path, doc in docs if path.endswith("source-manifest.json")]
        index = pair_index(manifest_docs or [doc for path, doc in docs if path.endswith(("-observations.json", "retained-manifest.json"))])
        for path, doc in docs:
            if not path.endswith("-observations.json"):
                continue
            lists = [doc[k] for k in LISTS if isinstance(doc.get(k), list)]
            if len(lists) != 1 or any(not isinstance(r, dict) for r in lists[0]):
                unresolved.append(path)
                continue
            for row in lists[0]:
                groups.append(assess(row, doc, index, path, run, sector))
    counts = Counter(g.id for g in groups)
    # Do not choose a winner, even when duplicates are identical.
    from dataclasses import replace
    groups = [replace(g, lane="hold", reason="duplicate_group_id", priority=3)
              if counts[g.id] > 1 else g for g in groups]
    return groups, unresolved


def fair_queue(groups):
    """Round-robin across sectors and within sector subjects, per priority."""
    for priority in range(4):
        queues = defaultdict(lambda: defaultdict(deque))
        for g in sorted(groups, key=lambda g: (g.run, g.id, g.path)):
            if g.priority == priority:
                queues[g.sector][g.subject].append(g)
        active = {s: deque(queues[s].values()) for s in SECTORS}
        while any(active.values()):
            for s in SECTORS:
                if active[s]:
                    q = active[s].popleft()
                    yield q.popleft()
                    if q:
                        active[s].append(q)


def read_checkpoint(commit):
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("Exact checkpoint SHA required")
    out = subprocess.check_output(["git", "ls-tree", "-r", "-z", commit, "--", ROOT])
    docs = {}
    for entry in out.split(b"\0"):
        if not entry:
            continue
        meta, path_b = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = path_b.decode()
        if not path.startswith(ROOT) or not path.endswith(("-observations.json", "source-manifest.json", "retained-manifest.json")):
            continue
        if mode not in ("100644", "100755") or kind != "blob":
            raise ValueError("Non-regular research input")
        if int(subprocess.check_output(["git", "cat-file", "-s", oid])) > 8_000_000:
            raise ValueError("Oversized research input")
        data = subprocess.check_output(["git", "cat-file", "blob", oid])
        doc = json.loads(data)
        if not isinstance(doc, dict):
            raise ValueError("Unsupported research document")
        docs[path] = doc
    return docs


def summary(groups, unresolved):
    return {"groups": len(groups), "sectors": {s: dict(Counter(g.lane for g in groups if g.sector == s)) for s in SECTORS},
            "reasons": dict(Counter(g.reason for g in groups)),
            "unresolved_files": unresolved,
            "queue_digest": canonical_digest([(g.path, g.id, g.digest, g.lane, g.pairs) for g in fair_queue(groups)]),
            "authority": "candidate inventory only; zero admissions"}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint")
    args = parser.parse_args()
    print(json.dumps(summary(*inventory(read_checkpoint(args.checkpoint))), indent=2))
