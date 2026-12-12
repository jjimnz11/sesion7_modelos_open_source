"""Actualiza el README desde las evidencias guardadas, sin ejecutar modelos."""
from pathlib import Path
import json
R=Path(__file__).resolve().parent
def read(name):return json.loads((R/name).read_text())
def actualizar():
 metrics=read('resultados/comparacion-s7.json');training=read('modelos/lora-soporte/entrenamiento.json')
 selection=read('resultados/validacion_fewshot/seleccion_congelada.json');reserve=read('resultados/reserva_test.json')
 hub=read('material/evidencias/huggingface-recarga.json');visibility=read('material/evidencias/huggingface-visibilidad.json')
 assert hub['repo']==visibility['repo']
 final_loss=[x['eval_loss'] for x in training['log_history'] if 'eval_loss' in x][-1]
 table='| Condición | JSON válido | Categoría | Prioridad | Ambas etiquetas |\n|---|---:|---:|---:|---:|\n'
 for name,label in [('qwen_base','Modelo base'),('qwen_fewshot','Few-shot'),('qwen_lora','LoRA')]:
  m=metrics[name];assert m['casos']==30
  table+='| '+label+' | '+' | '.join(f"{m[k]}/30 ({m[k]/30*100:.1f} %)" for k in ['json_valido','categoria_correcta','prioridad_correcta','ambas_correctas'])+' |\n'
 text=f'''# S7 · Fine-tuning de Qwen3-0.6B con LoRA

He ajustado Qwen3-0.6B para clasificar incidencias de soporte y devolver un JSON con `categoria`, `prioridad` y `respuesta`. He comparado el modelo base, el modelo con ejemplos en el prompt (few-shot) y el modelo ajustado con LoRA.

La entrega incluye el adaptador entrenado, los datos, el código, el notebook ejecutado y las respuestas originales. Para revisarla no hace falta volver a entrenar ni publicar nada.

## Por dónde empezar

1. [S7_Entrega.ipynb](S7_Entrega.ipynb): recorrido explicado, código y salidas ejecutadas. El apartado **2.1** explica la selección del prompt; el **5**, la comparación final; y el **8**, la publicación y recarga desde Hugging Face.
2. [INFORME_ENTREGA.md](INFORME_ENTREGA.md): método, métricas, resultados, límites y enlace al adaptador.
3. [COMPROBACION_REQUISITOS.md](COMPROBACION_REQUISITOS.md): cada requisito y la evidencia que lo respalda.

## Resultados finales

Mismos 30 casos de test en las tres condiciones. «Ambas etiquetas» exige acertar categoría y prioridad en el mismo caso; las respuestas inválidas permanecen en el denominador.

{table}
Entrenamiento: **2 épocas**, {training['duracion_s']:.1f} segundos de entrenamiento y guardado, pérdida media de entrenamiento **{training['metricas']['train_loss']:.6f}** y pérdida final de validación **{final_loss:.6f}**. La pérdida por token y la exactitud de clasificación miden aspectos distintos.

Las cifras se corresponden con [resultados/comparacion-s7.json](resultados/comparacion-s7.json), el [CSV](resultados/comparacion-s7.csv) y las 90 salidas originales de [resultados/test/](resultados/test/).

## Modelo, datos y método

He utilizado `Qwen/Qwen3-0.6B`, revisión `{training['experimento']['revision']}`. Su tamaño permite esta práctica en el Apple M4 de 16 GB utilizado; dispone de pesos abiertos, licencia Apache-2.0 y soporte en Transformers/PEFT. [Ficha del modelo base](https://huggingface.co/Qwen/Qwen3-0.6B). La licencia MIT del código se conserva en [LICENSE](LICENSE).

Los datos son sintéticos: **240 ejemplos de train, 30 de validación, 30 de test final y 6 de desarrollo**. Train contiene 40 situaciones con seis prefijos; 240 filas no representan 240 situaciones independientes. `comprobar.py` verifica cantidades, formato, familias, duplicados y hashes sin modificar los datos.

Categorías: acceso, facturacion, tecnico y consulta. Prioridades: alta para impacto colectivo o exposición de datos; media para bloqueo individual o problemas de cobro; baja para consultas o fallos sin bloqueo. Reglas completas en [prompts/basico.txt](prompts/basico.txt).

LoRA mantiene congelada la base y aprende matrices adicionales: r=8, alpha=16, dropout=0,05, siete proyecciones (q/k/v/o/gate/up/down), dos épocas, batch 2, acumulación 4, learning rate 0,0002 y semilla 42. La pérdida se calcula solo sobre la respuesta, excluyendo el prompt mediante `labels=-100`.

## Selección del prompt con validación

He comparado el prompt básico y dos propuestas few-shot sobre validación. Los cuatro y seis ejemplos obtuvieron **{selection['resultados_validacion']['cuatro_ejemplos']['ambas_correctas']}/30** y **{selection['resultados_validacion']['seis_ejemplos']['ambas_correctas']}/30** aciertos conjuntos, respectivamente, frente a **{selection['resultados_validacion']['base_validacion']['ambas_correctas']}/30** del prompt básico. La regla de desempate fijada previamente seleccionó **{selection['seleccion']}**, por utilizar menos ejemplos.

Los ejemplos elegidos son `{', '.join(selection['ids'])}` y proceden de train. La elección quedó congelada el `{selection['congelado_utc']}`. Después se creó la reserva final de 30 casos el `{reserve['creado_utc']}`. No se modificó el prompt ni el modelo a partir de sus resultados.

El adaptador reutilizado se entrenó con los mismos train y validación. Su registro conserva el manifiesto del ensayo de entrenamiento; el manifiesto actual identifica el prompt y el test finales. Los hashes de train y validación coinciden en ambos. La evaluación preliminar se conserva en el histórico local, excluido del ZIP.

La comparación usa la misma plantilla, `enable_thinking=False`, generación greedy y máximo de 180 tokens. Base y LoRA reciben idénticas instrucciones. No se impone el formato JSON, no se reparan salidas y no se realizan reintentos correctores.

## Entorno y revisión sin repetir el experimento

Todos los comandos se ejecutan desde la carpeta que contiene este README. El entorno utilizado es **Python 3.12**. En este Mac ya está instalado en `~/Desktop/envs/s7-finetuning`; no hace falta reinstalarlo:

```bash
source "$HOME/Desktop/envs/s7-finetuning/bin/activate"
cd "$HOME/Desktop/AI ENGINEERING/sesion 7 - modelos open source/sesion-7-finetuning"
export HF_HOME="$PWD/.cache/huggingface"
python -m pip check
python comprobar.py
python -m unittest test_entrega -v
```

Para preparar una copia descomprimida en **otro equipo**, desde su carpeta raíz:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements-training.lock
python -m pip install -r requirements-entrega.txt
export HF_HOME="$PWD/.cache/huggingface"
python comprobar.py
python -m unittest test_entrega -v
```

En Windows, la activación equivalente es `.venv\\Scripts\\Activate.ps1`; los comandos de Python son los mismos. El entrenamiento necesita memoria suficiente; el entorno original utilizó MPS en el Mac. La primera consulta o entrenamiento en otro equipo descarga los pesos base, que no se incluyen en el ZIP.

En VS Code, abre `S7_Entrega.ipynb`, pulsa **Seleccionar el kernel** y elige el intérprete de `envs/s7-finetuning/bin/python` en este Mac, o `.venv` en otro equipo. Con `RUN_TRAINING=False` y `RUN_EVALUATION=False`, **Ejecutar todo** comprueba los datos y muestra las evidencias guardadas: no entrena, no genera nuevas respuestas y no publica archivos.

## Si se quiere realizar una ejecución nueva

Estos pasos son independientes de la revisión del trabajo entregado. Los scripts rechazan destinos ocupados para conservar las evidencias.

**Entrenamiento nuevo, con la misma receta:**

```bash
python entrenar.py --salida modelos/repeticion-lora
```

La carpeta `modelos/repeticion-lora` debe ser nueva o estar vacía. Este comando no reemplaza el adaptador ni las tablas de la entrega.

**Comprobar el adaptador entregado con los seis casos de desarrollo:**

```bash
python scripts/evaluar_qwen.py --condicion qwen_lora --split desarrollo --adaptador modelos/lora-soporte --salida resultados/prueba-desarrollo-nueva.jsonl
```

El archivo de salida debe ser nuevo. No se utiliza test para elegir cambios. Para evaluar el adaptador de una repetición, se cambia `--adaptador` a su nueva carpeta y se usa otro archivo de salida.

`evaluar.py` conserva los lotes finales ya existentes si sus IDs y manifiesto coinciden; no vuelve a generar sus respuestas. Si falta un lote, lo ejecuta. `probar_adaptador.py` corresponde a la primera prueba local y se detiene si ya existe `resultados/recarga-local.json`.

`validar_fewshot.py` y `crear_test_reserva.py` documentan el proceso seguido para seleccionar el prompt y crear el test final. Sus evidencias ya están incluidas; no hay que ejecutarlos para revisar esta entrega. Ambos protegen sus salidas y la selección se hace antes de evaluar test.

## Publicación y recarga desde Hugging Face

Repositorio **{'público' if not visibility['private'] else 'privado'}**: [{hub['repo']}](https://huggingface.co/{hub['repo']}). Se publicaron el adaptador LoRA, su configuración, el registro de entrenamiento y la model card. Los pesos base se obtienen del repositorio de Qwen.

La recarga se comprobó descargando el commit `{hub['revision']}` y generando una respuesta con el adaptador descargado. Evidencias: [huggingface-recarga.json](material/evidencias/huggingface-recarga.json) y [huggingface-visibilidad.json](material/evidencias/huggingface-visibilidad.json). No se necesita contratar un endpoint.

`scripts/publicar_adaptador.py` crea un repositorio privado **nuevo** y comprueba su recarga; no sirve para repetir la publicación sobre el repositorio que ya existe. La publicación y su cambio a público ya están realizados.

## Dónde están las evidencias

| Ruta | Contenido |
|---|---|
| `datos/`, `prompts/`, `config/` | Datos y protocolo final conservados para reutilizar en S8 |
| `resultados/auditoria.json` | Comprobación de particiones y hashes |
| `resultados/validacion_fewshot/` | Plan previo, 90 salidas de validación y selección congelada |
| `resultados/reserva_test.json` | Creación del test después de fijar el prompt |
| `modelos/lora-soporte/` | Pesos LoRA, configuración, tokenizer y métricas de entrenamiento |
| `resultados/entrenamiento.log` y `resultados/perdida.png` | Registro y curva del entrenamiento |
| `resultados/test/` | 90 respuestas originales de la comparación final |
| `resultados/comparacion-s7.csv` y `.json` | Métricas por condición |
| `resultados/analisis-errores.json` | Tres errores de LoRA con sus salidas originales |
| `material/evidencias/` | Publicación, descarga, recarga y visibilidad del repositorio |
| `resultados/revision-entrega.json` | Verificación de archivos, métricas, notebook y comandos del README |

## Actualizar el README y preparar el ZIP

El README se genera a partir de las evidencias para mantener sincronizados los resultados, la selección y el commit publicado:

```bash
python actualizar_readme.py
python empaquetar.py
```

El ZIP se guarda **en la carpeta superior** como `entrega-sesion-7-actualizada.zip`. Contiene el código, el notebook, los datos, el adaptador, las métricas y las evidencias de Hugging Face. Excluye `.venv`, `.cache`, `.env`, `.git` e `historico`. [integridad-entrega.json](integridad-entrega.json) identifica los archivos incluidos mediante SHA-256.

`generar_entrega.py` reconstruye el informe y el notebook desde los resultados. Es una herramienta de mantenimiento: al reconstruir el notebook deja sus celdas sin salidas, por lo que no se necesita ejecutarla para leer o entregar el notebook ya ejecutado.

## Límites

El corpus es pequeño y sintético; estos porcentajes no garantizan el mismo rendimiento con incidencias reales. La evaluación de etiquetas no sustituye una revisión de la utilidad de la respuesta breve. No se han medido energía ni amortización del equipo; el coste local se registra como desconocido.
'''
 (R/'README.md').write_text(text)
if __name__=='__main__':actualizar()
