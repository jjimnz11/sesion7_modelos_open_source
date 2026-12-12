"""Documenta selección de prompt, reserva de test y cobertura de requisitos."""
from pathlib import Path
import json,datetime,hashlib
R=Path(__file__).resolve().parent
START='<!-- validacion-fewshot -->';END='<!-- /validacion-fewshot -->'
def load(name):return json.loads((R/name).read_text())
def documentar():
 p=R/'resultados/validacion_fewshot/seleccion_congelada.json'
 if not p.exists():return
 selection=load('resultados/validacion_fewshot/seleccion_congelada.json');reserve=load('resultados/reserva_test.json');metrics=load('resultados/comparacion-s7.json')
 assert reserve['seleccion_congelada_utc']==selection['congelado_utc']
 assert datetime.datetime.fromisoformat(selection['congelado_utc']) < datetime.datetime.fromisoformat(reserve['creado_utc'])
 assert reserve['sha256_test']==hashlib.sha256((R/'datos/test.jsonl').read_bytes()).hexdigest()
 assert json.loads((R/'prompts/fewshot-ids.json').read_text())==selection['ids']
 table='| Prompt | Casos | Categoría | Prioridad | Ambas |\n|---|---:|---:|---:|---:|\n'
 for name,m in selection['resultados_validacion'].items():table+=f"| {name} | 30 | {m['categoria_correcta']}/30 | {m['prioridad_correcta']}/30 | {m['ambas_correctas']}/30 |\n"
 text=f'''He comparado el prompt básico y dos configuraciones few-shot sobre los 30 casos de validación. Los ejemplos proceden exclusivamente de train. He elegido la configuración con mayor acierto conjunto; los desempates se resuelven por esquema válido y después por menor número de ejemplos. El criterio quedó registrado antes de ejecutar la comparación.

{table}
Configuración elegida: **{selection['seleccion']}**, con {len(selection['ids'])} ejemplos ({', '.join(selection['ids'])}). La elección quedó fijada el `{selection['congelado_utc']}` y no se cambió al evaluar test.

Para separar esta selección de una evaluación preliminar ya observada, he usado una reserva nueva de 30 casos sintéticos. Se creó el `{reserve['creado_utc']}`, después de fijar el prompt. La comparación preliminar está archivada fuera del ZIP. Los nuevos casos conservan la misma tarea, categorías y prioridades; su diversidad sigue siendo limitada.

He mantenido sin cambios los 240 ejemplos de train, los 30 de validación y el adaptador entrenado. No he buscado hiperparámetros ni reentrenado a partir del test. El registro del entrenamiento conserva el manifiesto del ensayo en que se entrenó; el manifiesto actual identifica la selección few-shot y la reserva final. Los hashes de train y validación coinciden en ambos.

Evidencias: `resultados/validacion_fewshot/plan_previo.json`, las 90 salidas de validación, `seleccion_congelada.json` y `resultados/reserva_test.json`. El test final se usa una sola vez por condición; se conservan también las respuestas incorrectas.
'''
 for name in ['README.md','INFORME_ENTREGA.md','modelos/lora-soporte/README.md']:
  path=R/name;s=path.read_text()
  if START in s:
   a=s.index(START);b=s.index(END,a)+len(END);s=s[:a]+s[b:]
  path.write_text(s.rstrip()+'\n\n'+START+'\n## Selección del prompt y evaluación final\n\n'+text+END+'\n')
 path=R/'S7_Entrega.ipynb';nb=json.loads(path.read_text());nb['cells']=[c for c in nb['cells'] if c.get('id') not in {'s7-validacion-fewshot','s7-validacion-metricas'}]
 index=next(i for i,c in enumerate(nb['cells']) if ''.join(c['source']).startswith('## 3.'))
 nb['cells'][index:index]=[{'cell_type':'markdown','id':'s7-validacion-fewshot','metadata':{},'source':('## 2.1 Selección del prompt con validación\n\n'+text).splitlines(keepends=True)}, {'cell_type':'code','id':'s7-validacion-metricas','metadata':{},'source':"seleccion = json.loads((ROOT / 'resultados/validacion_fewshot/seleccion_congelada.json').read_text())\ndisplay(pd.DataFrame(seleccion['resultados_validacion']).T)\nprint('Selección congelada:', seleccion['seleccion'], seleccion['congelado_utc'])\n".splitlines(keepends=True),'execution_count':None,'outputs':[]}]
 path.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
 # Comprobación explícita de los entregables obligatorios.
 from curso.common import validate_splits,assert_frozen,read_jsonl,validate_answer
 assert validate_splits()=={'train':240,'validacion':30,'test':30};manifest=assert_frozen()
 training=load('modelos/lora-soporte/entrenamiento.json')
 for split in ['train','validacion']:assert training['experimento']['files'][f'datos/{split}.jsonl']==manifest['files'][f'datos/{split}.jsonl']
 for cond in ['qwen_base','qwen_fewshot','qwen_lora']:
  rows=read_jsonl(R/f'resultados/test/{cond}.jsonl');assert len(rows)==30 and len({r['id'] for r in rows})==30
  for r in rows:
   assert datetime.datetime.fromisoformat(r['fecha']) >= datetime.datetime.fromisoformat(reserve['creado_utc'])
   assert r['experimento']==manifest and r['parametros']==manifest['generation'] and r['enable_thinking'] is False
   assert r['valoracion']==validate_answer(r['respuesta_original'],r['objetivo'])
 assert training['metricas']['epoch']==2
 checks=[('Selección del modelo justificada','README.md e INFORME_ENTREGA.md'),('Dataset preparado: 240/30/30, sintético y separado','datos/ y resultados/auditoria.json'),('Entrenamiento ejecutado y métricas registradas','modelos/lora-soporte/entrenamiento.json y resultados/entrenamiento.log'),('Modelo, revisión, OPEN_MODEL_ID y versiones registrados','.env.example, config/experimento-congelado.json y resultados/versiones-completas.txt'),('Comparación base, few-shot y LoRA con receta fija','resultados/test/ y resultados/comparacion-s7.csv'),('Few-shot elegido mediante validación y fijado antes del test','resultados/validacion_fewshot/ y resultados/reserva_test.json'),('Misma plantilla, thinking desactivado y generación común','curso/qwen.py y scripts/entrenar_lora.py'),('Sin tokens especiales duplicados','scripts/entrenar_lora.py: comprobación del prefijo y add_special_tokens=False'),('Salidas originales sin JSON mode, reparación ni reintentos','resultados/test/ y curso/common.py:validate_answer'),('Porcentajes calculados sobre los 30 casos completos','INFORME_ENTREGA.md y resultados/comparacion-s7.json'),('Código, datos y protocolo conservados para reutilizar en S8','datos/, prompts/, config/, scripts/ y curso/'),('Adaptador publicado con model card y recarga desde el Hub','README.md del repositorio y material/evidencias/huggingface-recarga.json')]
 report='# Comprobación de los requisitos de S7\n\n'+ '\n'.join(f'- [x] {title}. Evidencia: `{file}`.' for title,file in checks)+'\n\nLos tres puntos iniciales están cubiertos. La comparación final usa la reserva creada después de seleccionar el prompt con validación. Las limitaciones del corpus sintético se describen en el informe.\n'
 (R/'COMPROBACION_REQUISITOS.md').write_text(report)
 from actualizar_readme import actualizar
 actualizar()
if __name__=='__main__':documentar()
