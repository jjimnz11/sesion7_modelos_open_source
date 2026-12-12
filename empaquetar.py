"""Empaqueta código, notebook y evidencias; excluye histórico, claves y entorno."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib
R=Path(__file__).resolve().parent
if __name__=='__main__':
 required=['S7_Entrega.ipynb','INFORME_ENTREGA.md','modelos/lora-soporte/adapter_model.safetensors','modelos/lora-soporte/entrenamiento.json','resultados/comparacion-s7.json']
 for name in required:
  if not (R/name).is_file():raise FileNotFoundError(name)
 output=R.parent/'entrega-sesion-7-actualizada.zip'
 exclude={'.venv','.cache','historico','__pycache__','.git','.env','.DS_Store','.ipynb_checkpoints','checkpoints'}
 files=[p for p in R.rglob('*') if p.is_file() and not (set(p.relative_to(R).parts)&exclude) and p.suffix!='.zip']
 integrity={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.name!='integridad-entrega.json'}
 (R/'integridad-entrega.json').write_text(json.dumps(integrity,indent=2)+'\n')
 files=[p for p in files if p.name!='integridad-entrega.json']+[R/'integridad-entrega.json']
 with ZipFile(output,'w',ZIP_DEFLATED) as z:
  for p in files:z.write(p,Path(R.name)/p.relative_to(R))
 with ZipFile(output) as z:
  assert z.testzip() is None
  assert not any(set(Path(n).parts)&exclude for n in z.namelist())
 print(output,'·',round(output.stat().st_size/1024/1024,2),'MB')
