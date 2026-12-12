"""Genera documentación y notebook desde evidencias reales, sin entrenar ni evaluar."""
from pathlib import Path
import json, csv, hashlib, platform
R=Path(__file__).resolve().parent
def read(p):return json.loads((R/p).read_text())
def save(p,o):
 f=R/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
def main():
 t=read('modelos/lora-soporte/entrenamiento.json')
 reports=read('resultados/informe/resumen.json')
 conditions=['qwen_base','qwen_fewshot','qwen_lora']
 report={c:reports[c] for c in conditions}
 assert all(report[c]['casos']==30 for c in conditions)
 history=t['log_history']; vals=[x for x in history if 'eval_loss' in x]
 metrics=t['metricas']; last=vals[-1]
 rows={c:[json.loads(s) for s in (R/f'resultados/test/{c}.jsonl').read_text().splitlines()] for c in conditions}
 errors=[]
 for rec in rows['qwen_lora']:
  if not rec['valoracion']['ambas_correctas'] or not rec['valoracion']['esquema_valido']:
   errors.append({k:rec[k] for k in ['id','incidencia','objetivo','respuesta_original','valoracion']})
 errors=errors[:3]
 save('resultados/analisis-errores.json',{'criterio':'Primeros tres errores de LoRA en orden de test. Análisis posterior; no se modificó el sistema tras test.','casos':errors})
 keys=['json_valido','esquema_valido','categoria_correcta','prioridad_correcta','ambas_correctas']
 table='| Condición | JSON válido | Esquema válido | Categoría | Prioridad | Ambas |\n|---|---:|---:|---:|---:|---:|\n'
 for c in conditions:
  table+='| '+c+' | '+' | '.join(f"{report[c][k]}/30 ({report[c][k]/30*100:.1f} %)" for k in keys)+' |\n'
 save('resultados/comparacion-s7.json',report)
 with (R/'resultados/comparacion-s7.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['condicion','casos',*keys,'latencia_mediana_s','errores'])
  for c in conditions:w.writerow([c,30,*[report[c][k] for k in keys],report[c]['latencia_mediana_s'],report[c]['errores']])
 source='El modelo base tiene licencia Apache-2.0. La licencia MIT del código se conserva en `LICENSE`.'
 summary=f'''# Informe de entrega · S7 · Fine-tuning de Qwen3-0.6B

## Resumen

He entrenado Qwen3-0.6B con LoRA para clasificar incidencias y he comparado tres condiciones: modelo base, few-shot y LoRA. También he comprobado que el adaptador guardado se puede cargar y utilizar de nuevo.

## Elección del modelo

Qwen/Qwen3-0.6B, revisión `{t['experimento']['revision']}`. Lo he elegido porque es el modelo previsto para S7, admite LoRA mediante Transformers/PEFT y su tamaño permite entrenar localmente en Apple M4 con 16 GB. Sus pesos tienen licencia Apache-2.0. Que sus pesos sean abiertos no significa que todo su corpus de preentrenamiento sea público.

{source}

## Dataset y protocolo

240 ejemplos de train, 30 de validación, 30 de test final y 6 de desarrollo. Train contiene 40 situaciones con seis prefijos: la diversidad es limitada. Los IDs y familias no se envían al modelo. Datos sintéticos sin claves ni información personal. `resultados/auditoria.json` verifica separación, esquema y hashes del protocolo del experimento, que no se ha modificado.

Categorías: acceso, facturacion, tecnico y consulta. Prioridades según `prompts/basico.txt`: alta para impacto colectivo o exposición de datos, media para bloqueo individual o problemas de cobro, baja para consultas o fallos sin bloqueo.

Base y LoRA reciben las mismas instrucciones. He elegido los ejemplos few-shot de train comparando dos propuestas sobre validación y he fijado la elección antes del test final. Misma plantilla con enable_thinking=False, greedy y máximo de 180 tokens. Las salidas se conservan sin reparar, imponer formato ni reintentar. JSON válido, esquema y etiquetas se miden por separado con el validador común; denominador de 30, incluidos los errores.

## Entrenamiento ejecutado

- Fecha registrada (UTC): {t['fecha']}.
- Hardware: Apple M4, 16 GB; ejecución {t['device']}.
- Receta fija: r=8, alpha=16, dropout=0,05, q/k/v/o/gate/up/down, dos épocas, batch 2 y acumulación 4, learning rate 0,0002, semilla 42.
- Pérdida solo sobre la respuesta; el prompt queda enmascarado con -100.
- Duración registrada de entrenamiento y guardado: {t['duracion_s']:.1f} segundos.
- Pérdida media de entrenamiento: {metrics['train_loss']:.6f}.
- Pérdida final de validación: {last['eval_loss']:.6f}.

La pérdida de entrenamiento es una media de los pasos, y no equivale a exactitud de clasificación. El historial y las versiones reales están en `modelos/lora-soporte/entrenamiento.json`. El adaptador se guardó con éxito y se recargó en otro proceso; evidencia en `resultados/recarga-local.json`.

## Comparación sobre los 30 casos de test

{table}
Las cifras proceden de esta ejecución. Las latencias y tokens por caso constan en los JSONL; el coste local es desconocido, no cero (no se midieron energía ni amortización del equipo).

## Límites y análisis de errores

Un único entrenamiento y 30 casos sintéticos por condición no prueban generalización a soporte real. Las paráfrasis y respuestas repetidas facilitan el aprendizaje. Los primeros errores de LoRA se conservan en `resultados/analisis-errores.json`, con entrada, objetivo y salida sin modificar. No he vuelto a entrenar ni cambiado los ejemplos después de consultar el test.

Como siguiente mejora, ampliaría el número de situaciones independientes y añadiría casos ambiguos de prioridad con etiquetas revisadas. También evaluaría por separado si la respuesta breve resulta útil. Estas propuestas requerirían nuevos datos de evaluación y una identidad de experimento distinta.

## Archivos de evidencia

- `S7_Entrega.ipynb`: recorrido explicativo con resultados de esta ejecución.
- `datos/`, `prompts/`, `config/`: datos y protocolo congelado.
- `modelos/lora-soporte/`: adaptador, tokenizer y registro del entrenamiento.
- `resultados/test/`: 90 respuestas originales, 30 por condición.
- `resultados/comparacion-s7.csv`: conteos y latencia por condición.
- `resultados/entrenamiento.log`: registro del entrenamiento.

'''
 (R/'INFORME_ENTREGA.md').write_text(summary)
 card=f'''---
language:
- es
license: apache-2.0
base_model: Qwen/Qwen3-0.6B
library_name: peft
pipeline_tag: text-generation
tags:
- lora
- synthetic-data
---
# S7 · Qwen3-0.6B · Soporte educativo

Adaptador LoRA de `{t['experimento']['model']}`, revisión `{t['experimento']['revision']}`, para devolver categoría, prioridad y respuesta en JSON en español.

## Datos

{source}

240 train, 30 validación, 30 test; familias separadas, sin duplicados de texto normalizado entre grupos. Dataset sintético y de diversidad limitada: 40 situaciones de train con seis prefijos. Categorías acceso/facturacion/tecnico/consulta. Prioridades alta/media/baja según el prompt de clasificación.

## Configuración y entorno

```json
{json.dumps(t['configuracion'],ensure_ascii=False,indent=2)}
```

Versiones de esta ejecución: `{json.dumps(t['versiones'])}`. Dispositivo: {t['device']}. Pérdida solo sobre la respuesta, sin usar test para entrenar. Misma plantilla y enable_thinking=False al entrenar y generar. Modo greedy y máximo de 180 tokens.

## Resultados propios

Pérdida media de entrenamiento {metrics['train_loss']:.6f}; pérdida final de validación {last['eval_loss']:.6f}. Duración registrada {t['duracion_s']:.1f} segundos.

{table}
## Uso

Cargar el modelo base de la revisión indicada con Transformers y el adaptador con PeftModel.from_pretrained. Usar el tokenizer del modelo base y el prompt de clasificación de la entrega. Para repetir localmente, ejecutar probar_adaptador.py. Los datos no son una base de búsqueda; el adaptador contiene parámetros aprendidos.

## Límites

Práctica educativa: corpus pequeño y sintético; 30 casos no demuestran calidad en producción. Puede generar etiquetas o JSON incorrectos. Las respuestas son sugerencias, no acciones ejecutadas. No se reajustó el sistema después de test. Licencia del modelo base y adaptador: Apache-2.0; código: MIT.
'''
 (R/'modelos/lora-soporte/README.md').write_text(card)
 # Notebook autocontenido en la carpeta; las celdas no entrenan ni publican por defecto.
 cells=[]
 def md(s):cells.append({'cell_type':'markdown','metadata':{},'source':s.splitlines(keepends=True)})
 def code(s):cells.append({'cell_type':'code','metadata':{},'source':s.splitlines(keepends=True),'execution_count':None,'outputs':[]})
 md('# S7 · Fine-tuning de Qwen3-0.6B\n\nEn esta práctica he ajustado Qwen3-0.6B con LoRA y he comparado sus respuestas con las del modelo base y la versión con ejemplos en el prompt. El notebook recoge los datos, el método y los resultados de la ejecución. Las celdas muestran los resultados guardados sin repetir automáticamente el entrenamiento ni la evaluación.')
 code('''from pathlib import Path
import json, os, sys, subprocess
import pandas as pd
from IPython.display import display, Markdown
ROOT = Path.cwd()
assert (ROOT / 'datos/train.jsonl').exists(), 'Abre el notebook desde la carpeta de entrega'
os.environ.setdefault('HF_HOME', str(ROOT / '.cache/huggingface'))
sys.path.insert(0, str(ROOT))
RUN_TRAINING = False
RUN_EVALUATION = False
''')
 md('## 1. Modelo y datos\n\nQwen3-0.6B es la base especificada para la sesión. Pesos abiertos, licencia Apache-2.0 y tamaño apto para el Mac utilizado. Se fija una revisión exacta. La auditoría comprueba los datos sin regenerarlos. Train tiene 240 filas, pero solo 40 situaciones con seis prefijos; esta limitación importa al interpretar resultados.')
 code('''from curso.common import validate_splits, assert_frozen, read_jsonl
counts = validate_splits()
manifest = assert_frozen()
display(pd.DataFrame([{'particion': k, 'ejemplos': v} for k, v in counts.items()]))
print('Modelo:', manifest['model'])
print('Revisión:', manifest['revision'])
train = read_jsonl(ROOT / 'datos/train.jsonl')
display(train[0])
''')
 md('## 2. Qué aprende LoRA\n\nLos pesos base quedan congelados. Se entrenan matrices pequeñas en siete proyecciones. Los IDs y familias sirven para trazabilidad, no entran al modelo. El prompt aporta contexto; labels=-100 excluye sus tokens de la pérdida. Se aprende a predecir la respuesta JSON. Train actualiza parámetros; validación mide sin actualizarlos; test se reserva para comparar al final.')
 code('''receipt = json.loads((ROOT / 'modelos/lora-soporte/entrenamiento.json').read_text())
display(receipt['configuracion'])
display(pd.DataFrame(list(receipt['versiones'].items()), columns=['libreria', 'version_real']))
''')
 md('## 3. Entrenamiento real y métricas\n\nLa ejecución está guardada. RUN_TRAINING=False permite inspeccionarla sin repetirla. Si lo activas, la carpeta de salida debe estar vacía; el script protege resultados existentes. Un ensayo nuevo necesita una ruta nueva y evidencias separadas. La pérdida por token no equivale a acierto de categoría o prioridad.')
 code('''if RUN_TRAINING:
    subprocess.run([sys.executable, 'entrenar.py'], cwd=ROOT, check=True)
receipt = json.loads((ROOT / 'modelos/lora-soporte/entrenamiento.json').read_text())
display(receipt['metricas'])
display(pd.DataFrame(receipt['log_history']))
print('Dispositivo:', receipt['device'])
print('Duración registrada (s):', receipt['duracion_s'])
''')
 md('## 4. Recarga local\n\nEste registro procede de cargar el adaptador guardado en un proceso nuevo y consultar un caso de desarrollo. La prueba utiliza el adaptador guardado en `modelos/lora-soporte`.')
 code("local = json.loads((ROOT / 'resultados/recarga-local.json').read_text())\ndisplay(local)\n")
 md('## 5. Comparación justa\n\nMismos 30 casos de test y generación: greedy, máximo 180 tokens y thinking desactivado. Base y LoRA reciben el mismo prompt. Few-shot usa la selección de ejemplos de train elegida en validación. Esa selección queda fijada antes del test final. Se guardan salidas originales sin JSON mode, reparación ni reintentos. Un único validador distingue JSON válido, esquema y aciertos; las salidas inválidas siguen en el denominador.')
 code('''if RUN_EVALUATION:
    subprocess.run([sys.executable, 'evaluar.py'], cwd=ROOT, check=True)
summary = json.loads((ROOT / 'resultados/comparacion-s7.json').read_text())
table = pd.DataFrame(summary).T
columns = ['casos','json_valido','esquema_valido','categoria_correcta','prioridad_correcta','ambas_correctas','errores']
display(table[columns])
percentages = table[['json_valido','esquema_valido','categoria_correcta','prioridad_correcta','ambas_correctas']].astype(float) / 30 * 100
display(percentages.round(2))
''')
 md('## 6. Errores y límites\n\nSe muestran hasta tres errores de LoRA, elegidos en orden de test. No se ajustó el modelo a partir de ellos. Un siguiente experimento debería ampliar situaciones independientes y revisar casos ambiguos de prioridad con otro test. No se demuestra utilidad real de la respuesta breve únicamente con las métricas de etiquetas.')
 code("errors = json.loads((ROOT / 'resultados/analisis-errores.json').read_text())\nfor case in errors['casos']:\n    display(case)\nif not errors['casos']:\n    print('Sin errores de etiquetas/esquema en estos 30 casos; no demuestra generalización.')\n")
 md('## 7. Entrega y reproducibilidad\n\nEl informe completo está en `INFORME_ENTREGA.md` y los pasos de ejecución en `README.md`. El ZIP contiene el código, los datos, el adaptador y los resultados. No he medido el consumo eléctrico ni el coste del equipo, por lo que el coste local figura como desconocido.')
 nb={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3 (S7)','language':'python','name':'python3'},'language_info':{'name':'python','version':platform.python_version()}},'nbformat':4,'nbformat_minor':5}
 for i,c in enumerate(cells):c['id']=f's7-{i:02d}'
 save('S7_Entrega.ipynb',nb)
 from documentar_validacion import documentar as documentar_validacion
 documentar_validacion()
 from documentar_publicacion import documentar
 documentar()
 from actualizar_readme import actualizar
 actualizar()
 print(table)
if __name__=='__main__':main()
