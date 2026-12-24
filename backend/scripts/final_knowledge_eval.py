"""Bounded, read-only Aura + actual Flask evaluation. No candidate or provider calls."""
from collections import Counter
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import logging
import os
from pathlib import Path
import re
import socket
import sys
from time import perf_counter
from unittest.mock import patch
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from scripts.phase52_kg_audit import QUERIES, compare, duplicates
from services.neo4j_service import Neo4jKnowledgeRepository, TOPICS_CYPHER, EVIDENCE_CYPHER, COUNTS_CYPHER

VERSION_QUERIES=("MATCH (m:KnowledgeMigration) WHERE m.state = 'APPLIED' RETURN m.dataset_version AS version",
 'MATCH (n) WHERE (n:Fact OR n:Topic OR n:Source) AND n.batch_id IS NOT NULL RETURN DISTINCT n.dataset_version AS version')
ALLOW=frozenset((*QUERIES.values(),TOPICS_CYPHER,EVIDENCE_CYPHER,COUNTS_CYPHER,*VERSION_QUERIES))
STAMP=lambda: datetime.now(timezone.utc).isoformat()

@contextmanager
def temporary_sqlite(folder):
    import shutil
    path=folder/'temporary_sqlite'
    path.mkdir()
    try: yield str(path)
    finally:
        assert path.resolve().parent==folder.resolve() and path.name=='temporary_sqlite'
        shutil.rmtree(path)

def write(folder,name,value):
    with (folder/name).open('x',encoding='utf8') as f: json.dump(value,f,ensure_ascii=False,indent=2)

def main():
    if not os.getenv('SSL_CERT_FILE'): raise RuntimeError('Shared TLS bootstrap required')
    folder=ROOT/'outputs'/('final_knowledge_evaluation_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid4().hex[:8])
    folder.mkdir(parents=True)
    bench_path=ROOT/'data/evaluation/diabetes_knowledge_benchmark_v1.json'
    frozen=bench_path.read_bytes(); bench=json.loads(frozen)
    assert len(bench['questions'])==100
    (folder/'benchmark_snapshot.json').write_bytes(frozen)
    write(folder,'benchmark_freeze.json',dict(sha256=sha256(frozen).hexdigest(),frozen_utc=STAMP(),before_inventory_and_runtime=True))
    protected=[p for area in ('backend/agents','backend/services','backend/coordinator','backend/conversation','backend/api') for p in (ROOT/area).glob('*.py')]
    protected += [ROOT/p for p in ('data/knowledge/curated_knowledge.json','data/knowledge/candidates/phase52_enhancement_v2_c1.json','outputs/phase52c1_manifest_20261224.json','scripts/Initialize-TlsEnvironment.ps1')]
    hashes=lambda:{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in protected}
    before=hashes(); queries=[]; errors=[]; generation=[]; blocked_network=[]; dl_calls=[]
    logging.getLogger('neo4j').setLevel(logging.CRITICAL)
    def guarded_read(repo,query,params=None):
        if query not in ALLOW or re.search(r'\b(CREATE|MERGE|SET|DELETE|DROP|REMOVE|LOAD|FOREACH)\b',query,re.I):
            raise AssertionError('Query outside read-only allowlist')
        from neo4j import READ_ACCESS
        start=perf_counter()
        with repo._get_driver().session(database=repo.database,default_access_mode=READ_ACCESS) as session:
            with session.begin_transaction(timeout=30) as tx:
                result=tx.run(query,**(params or {})); rows=[r.data() for r in result]
                counters=result.consume().counters
                queries.append(dict(query=query,contains_updates=counters.contains_updates,
                  contains_system_updates=counters.contains_system_updates,rows=len(rows),latency_ms=round((perf_counter()-start)*1000,2)))
                assert not counters.contains_updates and not counters.contains_system_updates
                tx.rollback()
                return rows
    original_connect=socket.socket.connect
    original_connect_ex=socket.socket.connect_ex
    def restrict(original):
        def call(sock,address):
            if not isinstance(address,tuple) or address[1]!=7687:
                blocked_network.append({'port':address[1] if isinstance(address,tuple) else None})
                raise AssertionError('Only Aura Bolt port allowed')
            return original(sock,address)
        return call
    def no_provider(*args,**kwargs):
        generation.append('blocked_before_provider'); raise AssertionError('Provider forbidden')
    def no_dl(*args,**kwargs):
        dl_calls.append('blocked'); raise AssertionError('No assessment confirmation in benchmark')
    with temporary_sqlite(folder) as temp, ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ,{'LLM_ENABLED':'false','CHAT_HISTORY_PATH':str(Path(temp)/'history.sqlite3'), 'AUDIT_DB_PATH':str(Path(temp)/'audit.sqlite3')}))
        stack.enter_context(patch.object(Neo4jKnowledgeRepository,'_read',guarded_read))
        stack.enter_context(patch.object(socket.socket,'connect',restrict(original_connect)))
        stack.enter_context(patch.object(socket.socket,'connect_ex',restrict(original_connect_ex)))
        from services.llm_service import GeminiProvider
        stack.enter_context(patch.object(GeminiProvider,'generate',no_provider))
        from agents.dl_prediction_agent import DLPredictionAgent
        stack.enter_context(patch.object(DLPredictionAgent,'run',no_dl))
        repo=Neo4jKnowledgeRepository()
        if not repo.uri.startswith(('neo4j+s://','bolt+s://')): raise RuntimeError('Verified TLS scheme required')
        inventory={'created_utc':STAMP(),'status':'LIVE_RETRIEVAL_BLOCKED','database':{}}
        try:
            repo.verify_connectivity()
            for key,query in QUERIES.items():
                try: inventory['database'][key]=repo._read(query)
                except Exception as exc: errors.append(dict(stage='inventory',query=key,exception_class=type(exc).__name__))
            db=inventory['database']
            if all(k in db for k in ('topics','facts','sources')):
                inventory['status']='LIVE_INVENTORY_VERIFIED'
                topics=[r['properties'] for r in db['topics']]; sources=[r['properties'] for r in db['sources']]
                facts=[{**r['properties'],'source_id':r['sources'][0] if len(r['sources'])==1 else r['sources']} for r in db['facts']]
                base=json.loads((ROOT/'data/knowledge/curated_knowledge.json').read_text(encoding='utf8'))
                inventory['parity']={k:compare(base[k],rows,keys) for k,rows,keys in [
                  ('topics',topics,('name','summary','aliases','category','priority')),
                  ('facts',facts,('text','topic_id','source_id')),('sources',sources,('title','publisher','url'))]}
                inventory['parity']['relations_match']={(r['from_topic'],r['to_topic']) for r in base['relations']}=={(r['from_topic'],r['to_topic']) for r in db.get('topic_relations',[])}
                inventory['quality']={'duplicate_ids':{k:duplicates(v) for k,v in [('Topic',topics),('Fact',facts),('Source',sources)]},
                  'missing_provenance':[r['id'] for r in db['facts'] if not r['sources']],
                  'missing_source_urls':[s.get('id') for s in sources if not s.get('url')],
                  'wrong_fact_topic_edges':[r['id'] for r in db['facts'] if r['topics']!=[r['properties'].get('topic_id')]],
                  'wrong_source_cardinality':[r['id'] for r in db['facts'] if len(r['sources'])!=1],
                  'duplicate_fact_text':{text:ids for text,ids in ((t,[f['id'] for f in facts if f.get('text')==t]) for t in {f.get('text') for f in facts}) if len(ids)>1}}
                inventory['topic_categories']=dict(Counter(t.get('category','UNSPECIFIED') for t in topics))
        except Exception as exc: errors.append(dict(stage='connectivity',exception_class=type(exc).__name__))
        write(folder,'kg_inventory.json',inventory)
        print(json.dumps({'directory':str(folder.relative_to(ROOT)),'inventory':inventory['status'],'labels':inventory['database'].get('labels')}),flush=True)
        from app import create_app
        import api.routes as routes
        from conversation.diagnostics import evaluation_capture
        retrieval=[]; answers=[]
        def send(client,handle,headers,text,revision):
            events=[]; start=perf_counter()
            with evaluation_capture(events,synthetic=True,include_text=True):
                response=client.post('/api/chat',headers={**headers,'X-Conversation-Token':handle['conversation_token']},json={
                  'conversation_id':handle['conversation_id'],'client_message_id':str(uuid4()),'expected_revision':revision,'message':text})
            body=response.get_json(); payload=body.get('payload',{})
            return dict(http_status=response.status_code,latency_ms=round((perf_counter()-start)*1000,2),payload=payload,events=events,
              error=body.get('error'),envelope_status=body.get('status'))
        for index,q in enumerate(bench['questions'],1):
            # Fresh factory and persistent conversation avoid cross-question context and process quotas.
            start=perf_counter()
            if inventory['status']=='LIVE_INVENTORY_VERIFIED':
                raw=routes._kg_agent.run(str(uuid4()),q['question']).to_dict()
                retrieval.append(dict(question_id=q['question_id'],query=q['question'],raw=raw,
                  retrieved_fact_ids=[e['fact_id'] for e in raw.get('evidence',[])],selected_fact_ids=None,
                  expected_relevant_fact_ids=None,relevance_label_status='NOT_VERIFIED',scores=None,
                  latency_ms=round((perf_counter()-start)*1000,2),dependency_status='AVAILABLE' if raw['status']=='ok' else 'DEPENDENCY_UNAVAILABLE'))
            else:
                retrieval.append(dict(question_id=q['question_id'],query=q['question'],dependency_status='DEPENDENCY_UNAVAILABLE',retrieved_fact_ids=[],relevance_label_status='NOT_VERIFIED',latency_ms=None))
            if inventory['status']!='LIVE_INVENTORY_VERIFIED':
                answers.append(dict(question_id=q['question_id'],status='LIVE_RETRIEVAL_BLOCKED')); continue
            app=create_app(); client=app.test_client()
            assert app.extensions['chat_runtime']['llm'].settings.enabled is False
            workspace_response=client.post('/api/chat/workspaces',json={})
            if workspace_response.status_code!=201:
                write(folder,'workspace_error.json',workspace_response.get_json())
                raise RuntimeError('Workspace creation failed; see sanitized API error')
            workspace=workspace_response.get_json()['payload']
            headers={'X-Workspace-Token':workspace['workspace_token']}
            created=client.post('/api/chat/conversations',headers=headers,json={'external_llm_consent':False,'synthetic_data_only':True})
            if created.status_code!=201: raise RuntimeError('Conversation creation failed')
            handle=created.get_json()['payload']
            row=send(client,handle,headers,q['question'],0)
            # Never persist ownership/capability tokens in evaluation artifacts.
            row.update(question_id=q['question_id'],query=q['question'],fresh_conversation=True)
            answers.append(row)
            if index%10==0: print('completed '+str(index)+'/100',flush=True)
        write(folder,'retrieval_results.json',retrieval); write(folder,'end_to_end_answers.json',answers)
        # Optional lecturer scenario, independent of benchmark denominators.
        turns=['Thầy Quế có nên đi khám tiểu đường không?','Thầy Quế 60 tuổi, chưa có triệu chứng.',
          'Thầy chưa từng xét nghiệm đường huyết.','Vậy thầy có cần đi khám ngay không?','HbA1c là gì?',
          'Vậy xét nghiệm này có phù hợp với thầy không?']
        multi=[]
        if inventory['status']=='LIVE_INVENTORY_VERIFIED':
            client=create_app().test_client(); w=client.post('/api/chat/workspaces',json={}).get_json()['payload']
            headers={'X-Workspace-Token':w['workspace_token']}
            h=client.post('/api/chat/conversations',headers=headers,json={'external_llm_consent':False,'synthetic_data_only':True}).get_json()['payload']; revision=0
            for text in turns:
                row=send(client,h,headers,text,revision); row['query']=text; multi.append(row); revision=row['payload'].get('revision',revision)
        write(folder,'multiturn_results.json',multi)
        if inventory['status']=='LIVE_INVENTORY_VERIFIED':
            after_db={k:repo._read(QUERIES[k]) for k in ('topics','facts','sources','topic_relations','relationships')}
            write(folder,'kg_after.json',after_db)
            unchanged=all(after_db[k]==inventory['database'][k] for k in after_db)
        else: unchanged=None
        repo.close(); routes._kg_repo.close()
    write(folder,'read_query_ledger.json',queries)
    write(folder,'execution_integrity.json',dict(created_utc=STAMP(),benchmark_unchanged=bench_path.read_bytes()==frozen,
      protected_hashes_before=before,protected_hashes_after=hashes(),protected_unchanged=before==hashes(),
      query_allowlist=sorted(ALLOW),explicit_read_transactions_rolled_back=True,read_queries=len(queries),
      update_queries=sum(q['contains_updates'] or q['contains_system_updates'] for q in queries),
      aura_before_after_equal=unchanged,gemini_provider_attempts=len(generation),gemini_generation_calls=0,gemini_count_calls=0,
      provider_blocked_at_dispatch=True,network_only_bolt_7687=True,blocked_network=blocked_network,dl_attempts=dl_calls,
      temporary_sqlite_removed=True,production_history_accessed=False,env_file_edited=False,errors=errors))
    print('EVIDENCE='+str(folder.relative_to(ROOT)),flush=True)

if __name__=='__main__': main()
