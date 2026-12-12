"""Elige few-shot usando solo train/validación; no abre datos/test.jsonl."""
from pathlib import Path
import os,json,datetime,hashlib,time
R=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME',str(R/'.cache/huggingface'))
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY','1')
from curso.common import read_jsonl,basic_prompt,validate_answer,GENERATION,MODEL_ID,REVISION
from curso import qwen
CANDIDATES={'cuatro_ejemplos':['TR-001','TR-061','TR-121','TR-181'],'seis_ejemplos':['TR-043','TR-061','TR-121','TR-181','TR-031','TR-109']}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def run():
 out=R/'resultados/validacion_fewshot';out.mkdir(parents=True,exist_ok=False)
 train=read_jsonl(R/'datos/train.jsonl');valid=read_jsonl(R/'datos/validacion.jsonl');byid={r['id']:r for r in train}
 plan={'fecha':now(),'candidatos':CANDIDATES,'seleccion':'Máximo acierto conjunto; desempate por esquema válido, después menos ejemplos y orden de candidatos.','fuentes':['datos/train.jsonl','datos/validacion.jsonl'],'modelo':MODEL_ID,'revision':REVISION,'generacion':GENERATION,'enable_thinking':False}
 save(out/'plan_previo.json',plan)
 model,tok,device=qwen.load_qwen();summaries={}
 for name,ids in {'base_validacion':[],**CANDIDATES}.items():
  def build(incident,fewshot=False):
   msgs=[{'role':'system','content':basic_prompt()}]
   for i in ids:msgs.extend([{'role':'user','content':byid[i]['incidencia']},{'role':'assistant','content':json.dumps(byid[i]['objetivo'],ensure_ascii=False)}])
   return msgs+[{'role':'user','content':incident}]
  qwen.messages=build
  rows=[]
  with (out/f'{name}.jsonl').open('w') as f:
   for r in valid:
    output=qwen.generate(model,tok,device,r['incidencia'])
    row={'id':r['id'],'condicion':name,'ejemplos_ids':ids,'split':'validacion','fecha':now(),'incidencia':r['incidencia'],'objetivo':r['objetivo'],**output,'valoracion':validate_answer(output['respuesta_original'],r['objetivo'])}
    rows.append(row);f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush();print(name,r['id'],flush=True)
  summaries[name]={'casos':len(rows),**{k:sum(r['valoracion'][k] for r in rows) for k in ['json_valido','esquema_valido','categoria_correcta','prioridad_correcta','ambas_correctas']}}
 best=max(CANDIDATES,key=lambda n:(summaries[n]['ambas_correctas'],summaries[n]['esquema_valido'],-len(CANDIDATES[n])))
 record={'congelado_utc':now(),'seleccion':best,'ids':CANDIDATES[best],'criterio':plan['seleccion'],'resultados_validacion':summaries,'sha256_train':hashlib.sha256((R/'datos/train.jsonl').read_bytes()).hexdigest(),'sha256_validacion':hashlib.sha256((R/'datos/validacion.jsonl').read_bytes()).hexdigest(),'test_reserva_creado':False}
 save(out/'seleccion_congelada.json',record)
 print(json.dumps(record,ensure_ascii=False,indent=2),flush=True)
if __name__=='__main__':run()
