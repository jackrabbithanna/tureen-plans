
"""Ask gpt-6.2-sol for diagrams through a function tool. Stops at CAP dollars. ask.py OUT.json JOBS.json"""
import json,sys,os,threading,urllib.request,urllib.error,time
from concurrent.futures import ThreadPoolExecutor
KEY=os.path.expanduser('~/.config/tureen-test/openai-official.key')
CAP=float(os.environ.get('CAP','5')); lock=threading.Lock(); spent=[float(os.environ.get('SPENT','0'))]
TOOL={'type':'function','name':'draw_diagram','description':'Draw a diagram the person sees. The source is Mermaid 13 text, without a Markdown fence.','strict':False,
 'parameters':{'type':'object','properties':{'title':{'type':'string'},'source':{'type':'string','description':'The whole Mermaid source.'}},'required':['title','source'],'additionalProperties':False}}
EDIT={'type':'function','name':'edit_diagram','description':'Replace one exact passage of the current diagram. old_text must be found in it exactly once, character for character.','strict':False,
 'parameters':{'type':'object','properties':{'old_text':{'type':'string'},'new_text':{'type':'string'}},'required':['old_text','new_text'],'additionalProperties':False}}
def ask(job):
    with lock:
        if spent[0]>=CAP: return dict(job,error='cap reached')
    tool=EDIT if job.get('edit') else TOOL
    body={'model':'gpt-6.2-sol','instructions':job.get('instructions') or 'You are a coding assistant that documents software.','input':job['input'],
          'tools':[tool],'tool_choice':{'type':'function','name':tool['name']},'reasoning':{'effort':job.get('effort','low')},'store':False,'max_output_tokens':8000}
    for attempt in range(3):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/responses',json.dumps(body).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+open(KEY).read().strip()})
            t=time.time(); d=json.load(urllib.request.urlopen(r,timeout=180)); break
        except urllib.error.HTTPError as e:
            msg=e.read().decode()[:300]
            if e.code in(429,500,502,503) and attempt<2: time.sleep(5*(attempt+1)); continue
            return dict(job,error=f'{e.code} {msg}')
        except Exception as e:
            if attempt<2: continue
            return dict(job,error=repr(e))
    u=d.get('usage',{}); cost=u.get('input_tokens',0)*2e-6+u.get('output_tokens',0)*1e-5
    with lock: spent[0]+=cost
    calls=[o for o in d.get('output',[]) if o.get('type')=='function_call']
    try: args=json.loads(calls[0]['arguments'])
    except Exception as e: return dict(job,error='no call '+repr(e),status=d.get('status'),cost=cost)
    return dict(job,args=args,cost=cost,tokens=[u.get('input_tokens'),u.get('output_tokens'),(u.get('output_tokens_details') or {}).get('reasoning_tokens')],seconds=round(time.time()-t,1),status=d.get('status'))
jobs=json.load(open(sys.argv[2]))
with ThreadPoolExecutor(6) as ex: out=list(ex.map(ask,jobs))
json.dump(out,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
print('jobs',len(out),'errors',[(o['id'],o['error'][:160]) for o in out if 'error' in o],'spent',round(spent[0],4))
