"""Isolated handoff contract; no canonical/source records or real permissions."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tools.research.living_intelligence_handoff import blob, handoff

MAIN = 'a' * 40
DOT = 'b' * 40
SRC = 'c' * 64


class TestLivingIntelligenceHandoff(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.rows = [{"id":"g1","record_sha256":'d'*64,"decision":"held",
                      "publication":"not a new admission or publication",
                      "refs":[{"source_key":SRC}]}]
        self.sources = {SRC: {"effective_owner_lifecycle":"not established by static review"}}
        self.receipt = dict(complete=True, main_sha=MAIN, dot_sha=DOT,
                            authority_fingerprint='f'*64, group_records=1, source_identities=1,
                            decisions={"held":1}, new_source_admissions=0,
                            new_claim_publications=0, runtime_live_verified=False,
                            delta_counts={"status":"review_required","added":1,"unchanged":0,
                                          "changed_or_recheck":0,"absent_review":0})

    def write(self):
        idx = ''.join(json.dumps(r)+'\n' for r in self.rows).encode()
        sources = json.dumps(self.sources).encode()
        (self.root/'candidate-index.jsonl').write_bytes(idx)
        (self.root/'source-index.json').write_bytes(sources)
        self.receipt.update(index_blob=blob(idx),source_index_blob=blob(sources))
        receipt = json.dumps(self.receipt).encode()
        (self.root/'receipt.json').write_bytes(receipt)
        return blob(receipt)

    def test_pending_and_no_activation(self):
        r = handoff(self.root,self.write(),MAIN,DOT)
        self.assertEqual(r['status'],'pending_review')
        self.assertFalse(r['activation_ready'])
        self.assertEqual(r['new_claim_publications'],0)

    def test_stale_review_and_dot_even_on_noop(self):
        self.receipt['delta_counts'].update(status='no_op',added=0,unchanged=1)
        pin = self.write()
        self.assertEqual(handoff(self.root,pin,MAIN,DOT)['status'],'no_new_review_delta')
        r = handoff(self.root,pin,'e'*40,'1'*40)
        self.assertEqual(r['status'],'stale_checkpoint')
        self.assertIn('review_base_stale',r['blockers'])
        self.assertIn('research_checkpoint_stale',r['blockers'])
        self.assertFalse(r['activation_ready'])

    def test_receipt_or_index_tamper_rejected(self):
        pin = self.write()
        with self.assertRaises(ValueError):
            handoff(self.root,'0'*40,MAIN,DOT)
        (self.root/'candidate-index.jsonl').write_text('')
        with self.assertRaises(ValueError):
            handoff(self.root,pin,MAIN,DOT)

    def test_incomplete_or_claimed_production_rejected(self):
        self.receipt['complete'] = False
        with self.assertRaises(ValueError):
            handoff(self.root,self.write(),MAIN,DOT)
        self.receipt['complete'] = True
        self.receipt['new_claim_publications'] = 1
        with self.assertRaises(ValueError):
            handoff(self.root,self.write(),MAIN,DOT)

    def test_duplicate_and_dangling_rows_rejected(self):
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError):
            handoff(self.root,self.write(),MAIN,DOT)
        self.rows.pop()
        self.sources.clear()
        with self.assertRaises(ValueError):
            handoff(self.root,self.write(),MAIN,DOT)

    def test_inconsistent_delta_rejected(self):
        self.receipt['delta_counts']['added'] = 0
        with self.assertRaises(ValueError):
            handoff(self.root,self.write(),MAIN,DOT)


if __name__ == '__main__':
    unittest.main()
