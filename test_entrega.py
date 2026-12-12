"""Contratos de S7: comprueban separación, validador y conservación de resultados."""
import json,sys,tempfile,unittest
from pathlib import Path
from curso.common import ROOT,validate_splits,assert_frozen,read_jsonl,write_jsonl,validate_answer,messages
sys.path.insert(0,str(ROOT/'scripts'))
from resumir import summarize
from entrenar_lora import training_output
class EntregaS7(unittest.TestCase):
 def test_datos_sin_modificar(self):
  self.assertEqual(validate_splits(),{'train':240,'validacion':30,'test':30})
  self.assertTrue(assert_frozen())
 def test_detecta_fuga_de_familias(self):
  with tempfile.TemporaryDirectory() as tmp:
   for s in ['train','validacion','test']:
    rows=read_jsonl(ROOT/f'datos/{s}.jsonl')
    if s=='test':rows[0]['familia']=read_jsonl(ROOT/'datos/train.jsonl')[0]['familia']
    write_jsonl(Path(tmp)/f'{s}.jsonl',rows)
   with self.assertRaisesRegex(ValueError,'Familia'):validate_splits(tmp)
 def test_fewshot_solo_train(self):
  m=messages('Consulta nueva',True)
  train={r['incidencia'] for r in read_jsonl(ROOT/'datos/train.jsonl')}
  self.assertEqual(len(m),2 * len(json.loads((ROOT/'prompts/fewshot-ids.json').read_text())) + 2)
  self.assertTrue(all(x['content'] in train for x in m[1:-1] if x['role']=='user'))
 def test_sin_reparacion_y_metricas_separadas(self):
  expected={'categoria':'acceso','prioridad':'media','respuesta':'Comprueba el mensaje de error.'}
  for raw in ['```json\n'+json.dumps(expected)+'\n```','texto '+json.dumps(expected),'{"categoria":NaN}']:
   self.assertFalse(validate_answer(raw,expected)['json_valido'])
  result=validate_answer(json.dumps({**expected,'extra':True}),expected)
  self.assertTrue(result['json_valido']);self.assertFalse(result['esquema_valido']);self.assertTrue(result['ambas_correctas'])
 def test_error_sigue_en_denominador(self):
  e={'categoria':'acceso','prioridad':'media','respuesta':'Revisa el error.'}
  rows=[{'valoracion':validate_answer(raw,e),'latencia_s':None,'coste_usd':None} for raw in [json.dumps(e),'inválido']]
  s=summarize(rows);self.assertEqual(s['casos'],2);self.assertEqual(s['categoria_correcta'],1);self.assertIsNone(s['coste_usd'])
 def test_no_sobrescribe_adaptador(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'evidencia').write_text('conservar')
   with self.assertRaises(ValueError):training_output(p)
   self.assertEqual((p/'evidencia').read_text(),'conservar')
if __name__=='__main__':unittest.main(verbosity=2)
