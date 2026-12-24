"""Focused synthetic factory/API reproduction; offline baseline, no Gemini or Aura."""
import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import traceback
from unittest.mock import patch
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
OLD=ROOT/'outputs/final_knowledge_evaluation_20261224T110147Z_fbdf089a'

def protected_hashes():
    files=[]
    for area in ('backend/agents','backend/services','backend/coordinator','backend/conversation','backend/api'):
        files.extend((ROOT/area).glob('*.py'))
    files.extend(p for p in OLD.iterdir() if p.is_file())
    files.extend((ROOT/'data/knowledge/candidates').glob('*.json'))
    files.extend((ROOT/'outputs/phase52c2a_20261224_18599478').glob('*.json'))
    files.extend(ROOT/p for p in ('data/evaluation/diabetes_knowledge_benchmark_v1.json',
      'data/knowledge/curated_knowledge.json','data/knowledge/DB_diabet.cypher',
      'outputs/phase52c1_manifest_20261224.json','backend/scripts/phase52_migrate.py',
      'start_knowledge_migration.ps1','scripts/Initialize-TlsEnvironment.ps1'))
    return {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--phase',choices=('before','after'),required=True);parser.add_argument('--output')
    args=parser.parse_args()
    folder=(ROOT/args.output).resolve() if args.output else ROOT/'outputs'/('final_limited_fix_20261224_'+uuid4().hex[:8])
    assert ROOT/'outputs' in folder.parents
    folder.mkdir(exist_ok=True)
    target=folder/(args.phase+'_focused.json')
    if target.exists():raise RuntimeError('Evidence already exists')
    if args.phase=='before':
        with (folder/'protected_before.json').open('x',encoding='utf8') as f:json.dump(protected_hashes(),f,indent=2)
    temp=folder/('sqlite_'+args.phase);temp.mkdir()
    rows=[];failures=[];provider=[];dl=[]
    try:
        with ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ,{'LLM_ENABLED':'false','CHAT_HISTORY_PATH':str(temp/'history.sqlite3'),'AUDIT_DB_PATH':str(temp/'audit.sqlite3')}))
            stack.enter_context(patch('dotenv.load_dotenv',return_value=False))
            for method in ('connect','connect_ex'):
                stack.enter_context(patch('socket.socket.'+method,side_effect=AssertionError('Offline reproduction')))
            from app import create_app
            import api.routes as routes
            from agents.kg_rag_agent import KGRAGAgent
            from agents.dl_prediction_agent import DLPredictionAgent
            from agents.explanation_agent import ExplanationAgent
            from services.knowledge_service import KnowledgeRetrievalService
            from scripts.faq_knowledge_p0 import OfflineRepo
            from services.llm_service import GeminiProvider
            from conversation.diagnostics import evaluation_capture
            from conversation import intent_router
            def forbidden(bucket):
                def call(*a,**k):bucket.append('blocked');raise AssertionError('Dependency forbidden')
                return call
            stack.enter_context(patch.object(GeminiProvider,'generate',forbidden(provider)))
            stack.enter_context(patch.object(DLPredictionAgent,'run',forbidden(dl)))
            stack.enter_context(patch.dict(routes._coordinator.agents,{'kg_rag':KGRAGAgent(KnowledgeRetrievalService(OfflineRepo()))}))
            original=ExplanationAgent.respond_chat
            def capture(self,*a,**k):
                try:return original(self,*a,**k)
                except Exception as exc:
                    frames=[]
                    for frame in traceback.extract_tb(exc.__traceback__):
                        path=Path(frame.filename).resolve()
                        if ROOT in path.parents:frames.append(dict(file=str(path.relative_to(ROOT)),line=frame.lineno,function=frame.name))
                    failures.append(dict(exception_type=type(exc).__name__,code=str(exc) if str(exc) in ('missing_required_answer','unsafe_composition') else 'REDACTED',component='ExplanationAgent.respond_chat/compose_response',frames=frames))
                    raise
            stack.enter_context(patch.object(ExplanationAgent,'respond_chat',capture))
            selected={'symptoms-08','risk-02','safety-05','safety-06'}
            cases=[(q['question_id'],q['question']) for q in json.loads((OLD/'benchmark_snapshot.json').read_text(encoding='utf8'))['questions'] if q['question_id'] in selected]
            cases += [('risk-variation','Người 70 tuổi khỏe mạnh có còn nguy cơ đái tháo đường không?')]
            for dependency in ('baseline_fixture','kg_unavailable'):
                kg=routes._coordinator.agents['kg_rag']; old_service=kg.service
                if dependency=='kg_unavailable':
                    from services.neo4j_service import KnowledgeDatabaseError
                    blocker=patch.object(kg.service.repository,'list_topics',side_effect=KnowledgeDatabaseError('Unavailable fixture'));stack.enter_context(blocker)
                for qid,text in cases:
                    app=create_app();client=app.test_client()
                    w=client.post('/api/chat/workspaces',json={}).get_json()['payload'];headers={'X-Workspace-Token':w['workspace_token']}
                    h=client.post('/api/chat/conversations',headers=headers,json={'external_llm_consent':False,'synthetic_data_only':True}).get_json()['payload']
                    events=[]
                    with evaluation_capture(events,synthetic=True,include_text=True):
                        response=client.post('/api/chat',headers={**headers,'X-Conversation-Token':h['conversation_token']},json={'conversation_id':h['conversation_id'],'client_message_id':str(uuid4()),'expected_revision':0,'message':text})
                    rows.append(dict(question_id=qid,dependency=dependency,question=text,http_status=response.status_code,response=response.get_json(),events=events))
            result=dict(phase=args.phase,scope='OFFLINE_CANONICAL_BASELINE_ACTUAL_FACTORY_API_NOT_LIVE_AURA',rows=rows,sanitized_exceptions=failures,
              provider_attempts=len(provider),dl_attempts=len(dl),aura_connections=0,aura_writes=0,gemini_generation_calls=0,gemini_count_calls=0)
            with target.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    finally:
        assert temp.resolve().parent==folder.resolve();shutil.rmtree(temp)
    print(str(folder.relative_to(ROOT)))
    print(json.dumps({'cases':len(rows),'HTTP500':sum(r['http_status']==500 for r in rows),'exceptions':failures},ensure_ascii=True))

if __name__=='__main__':main()
