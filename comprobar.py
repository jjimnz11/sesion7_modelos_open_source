"""Valida los datos y el protocolo sin modificar ni regenerar el corpus."""
import json
from curso.common import validate_splits,assert_frozen,ROOT,read_jsonl
if __name__=='__main__':
 info={'splits':validate_splits(),'manifiesto':assert_frozen()}
 info['familias']={s:len({r['familia'] for r in read_jsonl(ROOT/f'datos/{s}.jsonl')}) for s in ['train','validacion','test']}
 print(json.dumps(info,ensure_ascii=False,indent=2))
 (ROOT/'resultados').mkdir(exist_ok=True)
 (ROOT/'resultados/auditoria.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
