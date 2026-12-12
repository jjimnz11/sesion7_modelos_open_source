"""Ejecuta una vez cada condición, sin cambiar el protocolo después de ver test."""
import os,sys,subprocess,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME',str(ROOT/'.cache/huggingface'))
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY','1')
from curso.common import assert_frozen,read_jsonl,validate_answer
if __name__=='__main__':
 frozen=assert_frozen()
 expected={r['id'] for r in read_jsonl(ROOT/'datos/test.jsonl')}
 for cond in ['qwen_base','qwen_fewshot','qwen_lora']:
  path=ROOT/f'resultados/test/{cond}.jsonl'
  if path.exists():
   rows=read_jsonl(path)
   if len(rows)!=30 or {r['id'] for r in rows}!=expected or any(r['experimento']!=frozen for r in rows):
    raise RuntimeError(f'Lote parcial o incompatible: {path}. Conservar y revisar; no repetir automáticamente.')
   print('Lote existente conservado:',cond,flush=True)
   continue
  subprocess.run([sys.executable,str(ROOT/'scripts/evaluar_qwen.py'),'--condicion',cond,'--split','test','--adaptador',str(ROOT/'modelos/lora-soporte'),'--salida',str(path)],cwd=ROOT,check=True)
 subprocess.run([sys.executable,str(ROOT/'scripts/resumir.py'),'--carpeta',str(ROOT/'resultados/test'),'--destino',str(ROOT/'resultados/informe')],cwd=ROOT,check=True)
