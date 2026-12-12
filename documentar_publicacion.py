"""Añade a la documentación la evidencia existente de publicación y recarga."""
from pathlib import Path
import json
R=Path(__file__).resolve().parent
START='<!-- publicacion-hf -->';END='<!-- /publicacion-hf -->'
def documentar():
 p=R/'material/evidencias/huggingface-recarga.json'
 if not p.exists():return
 record=json.loads(p.read_text());repo=record['repo'];revision=record['revision'];raw=record['recarga']['respuesta_original']
 visibility_path=R/'material/evidencias/huggingface-visibilidad.json'
 visibility=json.loads(visibility_path.read_text()) if visibility_path.exists() else record
 assert visibility['repo']==repo
 text=f'''He publicado el adaptador en [Hugging Face](https://huggingface.co/{repo}) y he comprobado su recarga desde el Hub. La comprobación descargó el commit `{revision}` y generó una respuesta con el adaptador descargado.

Repositorio: `{repo}`. Visibilidad actual: {'privada' if visibility['private'] else 'pública'}.

Consulta de comprobación: «Tengo un cargo duplicado en mi matrícula.»

Respuesta original:

```json
{raw}
```

La evidencia de la recarga está en `material/evidencias/huggingface-recarga.json`. La visibilidad actual y su comprobación están en `material/evidencias/huggingface-visibilidad.json`.
'''
 for name in ['README.md','INFORME_ENTREGA.md']:
  path=R/name;s=path.read_text()
  if START in s:
   a=s.index(START);b=s.index(END,a)+len(END);s=s[:a]+s[b:]
  path.write_text(s.rstrip()+'\n\n'+START+'\n## Publicación y recarga desde Hugging Face\n\n'+text+END+'\n')
 path=R/'S7_Entrega.ipynb';nb=json.loads(path.read_text())
 nb['cells']=[c for c in nb['cells'] if c.get('id')!='s7-publicacion-hf']
 nb['cells'].append({'cell_type':'markdown','id':'s7-publicacion-hf','metadata':{},'source':('## 8. Publicación y recarga desde Hugging Face\n\n'+text).splitlines(keepends=True)})
 path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
 from actualizar_readme import actualizar
 actualizar()
if __name__=='__main__':documentar()
