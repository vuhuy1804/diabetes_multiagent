"""Read-only preflight gates; no network, dotenv, database writes or temp resources."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import MagicMock, Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import phase52c2a_preflight as p
from services.neo4j_service import Neo4jKnowledgeRepository


class Record(dict):
    def data(self): return dict(self)


class ReadResult(list):
    def consume(self):
        return SimpleNamespace(counters=SimpleNamespace(contains_updates=False,contains_system_updates=False))


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.manifest=json.loads(p.MANIFEST.read_text(encoding='utf-8'))
        for target in ('socket.socket.connect','socket.socket.connect_ex','dotenv.load_dotenv'):
            guard=patch(target,side_effect=AssertionError('Offline only'));guard.start();self.addCleanup(guard.stop)

    def test_allowlist_rejects_every_write_and_suffix_before_dispatch(self):
        for query in p.READ_ALLOWLIST: p.assert_read_only(query)
        for query in ('CREATE ()','MERGE (n:Topic)','MATCH (n) SET n.x=1','MATCH (n) REMOVE n.x',
                      'MATCH (n) DELETE n','MATCH (n) DETACH DELETE n','DROP CONSTRAINT fixture',
                      'CALL db.checkpoint()','EXPLAIN CREATE ()','PROFILE CREATE ()','RETURN 1',
                      next(iter(p.READ_ALLOWLIST))+' CREATE ()'):
            tx=Mock()
            with self.assertRaises(ValueError): p.ReadOnlyTransaction(tx,[]).run(query)
            tx.run.assert_not_called()

    def test_actual_result_counter_adapter_and_update_rejection(self):
        tx=Mock(); tx.run.return_value=ReadResult([Record(count=201)]);audit=[]
        result=p.ReadOnlyTransaction(tx,audit).run(p.EXTRA_QUERIES['all_nodes'])
        self.assertEqual(result[0].data(),{'count':201});self.assertEqual(len(audit),1)
        self.assertFalse(audit[0]['contains_updates'])
        tx.run.return_value.consume=Mock(return_value=SimpleNamespace(counters=SimpleNamespace(contains_updates=True,contains_system_updates=False)))
        with self.assertRaises(ValueError):p.ReadOnlyTransaction(tx,[]).run(p.EXTRA_QUERIES['all_nodes'])

    def test_expected_hashes_are_checked_without_automatically_updating(self):
        self.assertTrue(p.integrity())
        with patch.object(p.migration,'file_hash',return_value='MISMATCH'):
            with self.assertRaises(ValueError):p.integrity()

    def test_structured_diff_preserves_paths_but_withholds_property_values(self):
        self.assertEqual(p.structured_diff(self.manifest,self.manifest),[])
        altered=deepcopy(self.manifest);altered['baseline']['nodes'][0]['props']['text']='SYNTHETIC_PRIVATE_VALUE'
        diff=p.structured_diff(self.manifest,altered)
        self.assertTrue(diff);self.assertNotIn('SYNTHETIC_PRIVATE_VALUE',json.dumps(diff))
        self.assertIn('reviewed_sha256',diff[0])

    def test_recovery_references_and_fact_cardinality(self):
        base=self.manifest['baseline'];p.validate_references(base)
        self.assertEqual(p.inventory(base)['KG_relationships'],308)
        self.assertEqual(p.inventory(self.manifest['post'])['KG_nodes'],221)
        orphan=deepcopy(base);orphan['edges'][0]['a']='Fact:missing'
        with self.assertRaises(ValueError):p.validate_references(orphan)
        missing=deepcopy(base)
        missing['edges']=[r for r in missing['edges'] if not (r['type']=='HAS_FACT' and r['b']=='Fact:f01')]
        with self.assertRaises(ValueError):p.validate_references(missing)

    def test_live_reader_uses_explicit_read_adapter_and_production_version_method(self):
        session=MagicMock();raw=session.begin_transaction.return_value.__enter__.return_value
        base=self.manifest['baseline'];audit=[]
        lookup={p.EXTRA_QUERIES['labels']:[{'label':'Fact','count':137}],
                p.EXTRA_QUERIES['all_nodes']:[{'count':201}],
                p.EXTRA_QUERIES['all_relationships']:[{'type':k,'count':v} for k,v in sorted(p.inventory(base)['relationships'].items())],
                p.EXTRA_QUERIES['version_marker']:[],p.EXTRA_QUERIES['version_owned']:[]}
        raw.run.side_effect=lambda query,**kw:ReadResult([Record(r) for r in lookup[query]])
        repo=Neo4jKnowledgeRepository.__new__(Neo4jKnowledgeRepository)
        previous=Mock(side_effect=AssertionError('Implicit read forbidden'));repo._read=previous
        with patch.object(p.migration,'read_snapshot',return_value=deepcopy(base)):
            actual,_,version=p.read_live(session,'fake',repo,audit)
        self.assertEqual(actual,base);self.assertEqual(version,'demo-kg-v1.3-p1')
        self.assertIs(repo._read,previous);previous.assert_not_called()
        raw.commit.assert_not_called();session.run.assert_not_called()

    def test_live_reader_rejects_unexpected_global_nodes(self):
        session=MagicMock();raw=session.begin_transaction.return_value.__enter__.return_value
        raw.run.side_effect=lambda query,**kw:ReadResult([Record(count=202)] if query==p.EXTRA_QUERIES['all_nodes'] else [])
        with patch.object(p.migration,'read_snapshot',return_value=deepcopy(self.manifest['baseline'])):
            with self.assertRaises(ValueError):p.read_live(session,'fake',Mock(),[])
        raw.commit.assert_not_called()


if __name__=='__main__':unittest.main()
