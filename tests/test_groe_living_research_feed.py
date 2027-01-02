from pathlib import Path
import subprocess
from dataclasses import replace
import pytest

from tools.research import groe_factory_research_feed as feed, groe_factory_inventory as inv


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "user.email", "test@example.com")
    return tmp_path


def commit(root, files):
    for name, value in files.items():
        p = root / name
        if value is None:
            p.unlink()
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(value)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "research wave")
    return git(root, "rev-parse", "HEAD")


def run_files(n, sector):
    base = inv.ROOT + f"2026-12-31-run-{n}-{sector}-"
    return {base+"subject-observations.json": "{}", base+"source-manifest.json": "{}"}


def group(n, sector, digest):
    return inv.Group(str(n), sector, "subject", "field", n, "path", digest, "independent_review",
                     "review", (("https://example.org/report", "a"*64),), 0)


def test_linear_whole_portfolio_append_preserves_stable_origin(repo):
    anchor = commit(repo, run_files(1, "banking"))
    first = commit(repo, run_files(2, "aviation") | {inv.ROOT+"README.md":"run 2"})
    second = commit(repo, run_files(3, "government") | {inv.ROOT+"README.md":"run 3"})
    old = feed.inspect(first, anchor=anchor, cwd=repo)
    new = feed.inspect(second, anchor=anchor, cwd=repo)
    a, b, c = group(1,"banking","a"*64), group(2,"aviation","b"*64), group(3,"government","c"*64)
    assert old.origin(a) == new.origin(a) == anchor
    assert old.origin(b) == new.origin(b) == first
    assert new.origin(c) == second
    assert feed.route(new, [a,b,c])[0] == {a.digest:anchor,b.digest:first,c.digest:second}
    assert new.added_files == 5 and new.commits == 2


@pytest.mark.parametrize("bad", ["outside", "modify", "delete", "executable", "symlink"])
def test_untrusted_change_holds_entire_feed(repo, bad):
    anchor = commit(repo, run_files(1, "banking"))
    old = next(iter(run_files(1, "banking")))
    if bad == "outside":
        head = commit(repo, {"tools/unsafe.py": "malicious"})
    elif bad == "modify":
        head = commit(repo, {old: "changed"})
    elif bad == "delete":
        head = commit(repo, {old: None})
    else:
        p = repo / (inv.ROOT+"new.json")
        if bad == "symlink":
            p.symlink_to("README.md")
        else:
            p.write_text("{}")
            p.chmod(0o755)
        git(repo,"add","-A")
        git(repo,"commit","-qm","bad")
        head = git(repo,"rev-parse","HEAD")
    with pytest.raises(feed.FeedHold):
        feed.inspect(head, anchor=anchor, cwd=repo)


def test_rewrite_and_restoration_still_hold(repo):
    anchor = commit(repo, run_files(1, "banking"))
    changed = next(iter(run_files(1, "banking")))
    commit(repo, {changed: "changed"})
    head = commit(repo, {changed: "{}"})
    with pytest.raises(feed.FeedHold):
        feed.inspect(head, anchor=anchor, cwd=repo)


def test_changed_or_unrelated_history_holds(repo):
    anchor = commit(repo, run_files(1, "banking"))
    git(repo,"checkout","--orphan","new")
    git(repo,"rm","-rf",".")
    other = commit(repo, run_files(2, "aviation"))
    with pytest.raises(feed.FeedHold):
        feed.inspect(other, anchor=anchor, cwd=repo)


def test_late_manifest_for_old_run_holds_only_affected_run(repo):
    anchor = commit(repo, run_files(1, "banking"))
    later = commit(repo, run_files(2, "aviation") | {
        inv.ROOT+"2026-12-31-run-1-banking-second-source-manifest.json": "{}"})
    inspected = feed.inspect(later, anchor=anchor, cwd=repo)
    a, b = group(1,"banking","a"*64), group(2,"aviation","b"*64)
    assert feed.route(inspected, [a,b]) == ({b.digest:later},{"amended_run_hold":1,"aviation":1})
    with pytest.raises(feed.FeedHold):
        inspected.origin(a)


def test_fetch_race_holds(monkeypatch):
    seq = iter(["a"*40, "b"*40])
    monkeypatch.setattr(feed, "_remote_head", lambda cwd=None:next(seq))
    monkeypatch.setattr(feed, "git", lambda *args, **kwargs: b"" if args[0]=="fetch" else ("a"*40).encode())
    with pytest.raises(feed.FeedHold):
        feed.fetch_head()


def test_existing_reviewer_replays_identical_archive_across_new_heads():
    from tests.test_groe_li8_factory_reviewer import scenario
    from tests.test_groe_li6_factory_delivery import BLOB
    from tools.research import groe_factory_reviewer as reviewer
    entries, config = scenario()
    groups = [g for g,r,p,c in entries]
    rows = {g.digest:(r,BLOB) for g,r,p,c in entries}
    originals = {p.sources[0].pair:c for g,r,p,c in entries}
    chosen = {g.digest:"a"*40 for g in groups}
    captured = []
    def submit(packet):
        r = packet["review"]
        captured.append((r["checkpoint"], r["archive_sha256"], r["claim_fingerprints"]))
        return dict(status="promoted",promoted_groups=1,canonical_mutations=2)
    args = dict(mode="deliver",read_original=lambda u,h:originals[u,h],submit_reviewed=submit,stable_origins=chosen)
    reviewer.run(groups,rows,config,checkpoint="b"*40,**args)
    reviewer.run(groups,rows,config,checkpoint="c"*40,**args)
    assert len(captured)==12 and captured[:6]==captured[6:]
    assert all(item[0]=="a"*40 for item in captured)
    chosen.pop(groups[0].digest)
    result = reviewer.run(groups,rows,config,checkpoint="d"*40,**args)
    assert result["outcomes"]=={"research_run_hold":1,"promoted":5}


def test_scheduled_catalogue_dry_default_and_fair_window_rotation():
    import json
    from tools.research import groe_factory_reviewer as reviewer, groe_factory_verify as ver
    from tests.test_groe_li8_factory_reviewer import scenario
    from tests.test_groe_li6_factory_delivery import BLOB
    entries,config=scenario()
    assert reviewer.scheduled_configuration("")==("dry",None)
    wrapped={"schema":"groe-scheduled-portfolio-v1","mode":"deliver","catalogue":config}
    assert reviewer.scheduled_configuration(json.dumps(wrapped))[0]=="deliver"
    with pytest.raises(ver.ReviewHold):
        reviewer.scheduled_configuration(json.dumps(config))
    groups=[g for g,r,p,c in entries];rows={g.digest:(r,BLOB) for g,r,p,c in entries}
    originals={p.sources[0].pair:c for g,r,p,c in entries}
    captured=[]
    def submit(packet):
        captured.append(packet["review"]["group_id"])
        return dict(status="promoted",promoted_groups=1,canonical_mutations=2)
    for run in range(4):
        report=reviewer.run(groups,rows,config,checkpoint="a"*40,mode="deliver",budget=2,rotation=run,
                           read_original=lambda u,h:originals[u,h],submit_reviewed=submit)
        assert report["outcomes"]=={"promoted":2,"deferred_cycle_capacity":4}
    assert captured[:6]==["factory-"+s for s in inv.SECTORS]
    assert captured[6:]==captured[:2]


def test_object_batch_fetch_only_exact_validated_missing_ids(monkeypatch):
    ids=[f'{i:040x}' for i in range(1,260)]
    available=set(ids[:1]); calls=[]
    def fake(*args, cwd=None, input=None, env=None):
        if args[0]=='cat-file':
            assert env['GIT_NO_LAZY_FETCH']=='1'
            return ''.join(f'{x} blob 42\n' if x in available else f'{x} missing\n'
                           for x in input.decode().splitlines()).encode()
        if args[:2]==('remote','get-url'):return feed.REPOSITORY.encode()
        if args[:2]==('config','--get'):return b'true'
        assert args==('-c','fetch.negotiationAlgorithm=noop','-c','protocol.version=2',
            'fetch','--no-tags','--no-recurse-submodules','--no-write-fetch-head',
            '--no-auto-gc','--filter=blob:none','--stdin','origin')
        batch=input.decode().splitlines()
        assert len(batch)<=feed.FETCH_BATCH and set(batch)<=set(ids)-available
        calls.append(batch); available.update(batch)
        return b''
    monkeypatch.setattr(feed,'git',fake)
    feed._prefetch_blobs(ids+ids[:1],None)
    assert [len(x) for x in calls]==[256,2] and available==set(ids)


@pytest.mark.parametrize('fault',['wrong_oid','wrong_type','oversized','empty','missing_after','wrong_origin','not_promisor'])
def test_object_batch_refuses_invalid_missing_or_untrusted_data(monkeypatch,fault):
    oid='a'*40
    def fake(*args,cwd=None,input=None,env=None):
        if args[0]=='cat-file':
            value={'wrong_oid':'b'*40+' blob 1','wrong_type':oid+' tree 1',
                   'oversized':oid+' blob 8000001','empty':oid+' blob 0'}.get(fault,oid+' missing')
            return (value+'\n').encode()
        if args[:2]==('remote','get-url'):
            return b'https://example.org/other.git' if fault=='wrong_origin' else feed.REPOSITORY.encode()
        if args[:2]==('config','--get'):
            return b'false' if fault=='not_promisor' else b'true'
        assert fault=='missing_after'
        return b''
    monkeypatch.setattr(feed,'git',fake)
    with pytest.raises(feed.FeedHold):feed._prefetch_blobs([oid],None)


def test_invalid_history_never_fetches_blobs(repo,monkeypatch):
    anchor=commit(repo,run_files(1,'aviation'))
    head=commit(repo,{'tools/research/untrusted.py':'x'})
    monkeypatch.setattr(feed,'_prefetch_blobs',lambda *_:pytest.fail('invalid history fetched'))
    with pytest.raises(feed.FeedHold):feed.inspect(head,anchor=anchor,cwd=repo)
