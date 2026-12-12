"""Comprueba la recarga local con un caso de desarrollo, no de test."""
import os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME',str(ROOT/'.cache/huggingface'))
from curso.common import read_jsonl,assert_frozen,validate_answer
from curso.qwen import load_qwen,generate
if __name__=='__main__':
 dest=ROOT/'resultados/recarga-local.json'
 if dest.exists():raise FileExistsError('La prueba ya existe; se conserva.')
 assert_frozen()
 row=read_jsonl(ROOT/'datos/desarrollo.jsonl')[3]
 model,tok,device=load_qwen(str(ROOT/'modelos/lora-soporte'))
 result=generate(model,tok,device,row['incidencia'])
 out={'id':row['id'],'incidencia':row['incidencia'],'objetivo':row['objetivo'],'origen':'recarga local',**result,'valoracion':validate_answer(result['respuesta_original'],row['objetivo'])}
 dest.write_text(json.dumps(out,ensure_ascii=False,indent=2))
 print(json.dumps(out,ensure_ascii=False,indent=2))
