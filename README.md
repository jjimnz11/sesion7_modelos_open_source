# Entrega S7 · Qwen3-0.6B con LoRA

En este proyecto he ajustado Qwen3-0.6B con LoRA para clasificar incidencias de soporte y responder en JSON. He comparado el modelo base, el modelo con ejemplos en el prompt y el modelo ajustado. Los resultados están en `resultados/` y el adaptador en `modelos/lora-soporte/`.

## Leer la entrega

Abre `S7_Entrega.ipynb` para el recorrido con salidas ejecutadas y `INFORME_ENTREGA.md` para los resultados y límites. El notebook muestra evidencias guardadas y no repite entrenamiento ni test al ejecutar todas las celdas. Para ejecutar sus celdas en un entorno nuevo, instala también `requirements-entrega.txt` y utiliza el kernel de este entorno.

## Elección del modelo

Qwen/Qwen3-0.6B es el modelo especificado para S7. Sus 0,6 mil millones de parámetros permiten esta práctica en el Mac Apple M4 de 16 GB; dispone de pesos abiertos, licencia Apache-2.0 y soporte en Transformers/PEFT. Se fija la revisión c1899de289a04d12100db370d81485cdf75e47ca. Ficha: https://huggingface.co/Qwen/Qwen3-0.6B. Pesos abiertos no implica acceso a todo el corpus original de preentrenamiento.

## Datos y método

240 ejemplos de entrenamiento, 30 de validación, 30 de test y 6 de desarrollo. Son datos sintéticos, con familias separadas y sin duplicados de texto normalizado entre particiones. Train contiene 40 situaciones con seis prefijos: 240 filas no representan 240 situaciones independientes. No se regeneran los datos. comprobar.py verifica cantidades, formato, separación y hashes contra el manifiesto del experimento.

Categorías: acceso, facturacion, tecnico y consulta. Prioridad alta: impacto colectivo explícito o exposición de datos; media: bloqueo individual o problema de cobro; baja: consultas o fallos sin bloqueo. Las reglas completas están en prompts/basico.txt.

LoRA: r=8, alpha=16, dropout=0,05, siete proyecciones (q/k/v/o/gate/up/down), dos épocas, batch 2 y acumulación 4, learning rate 0,0002, semilla 42. La pérdida se calcula solo sobre la respuesta; el prompt aporta contexto pero queda excluido mediante labels=-100. La receta está en scripts/entrenar_lora.py.

## Ejecutar

Desde esta carpeta, con Python 3.12:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-training.lock
.venv/bin/python comprobar.py
.venv/bin/python entrenar.py
.venv/bin/python probar_adaptador.py
.venv/bin/python evaluar.py
```

El entrenamiento exige una carpeta de salida vacía y no sobrescribe adaptadores. Para otro ensayo: `entrenar.py --salida modelos/otro-ensayo`. Una repetición independiente también requiere resultados separados. El test no se usa para elegir ajustes.

La evaluación conserva el mismo modelo, revisión, plantilla, thinking desactivado, generación greedy y máximo de 180 tokens en las tres condiciones. Few-shot utiliza los ejemplos de train seleccionados mediante validación. Un solo validador mide JSON, esquema, categoría, prioridad y ambas etiquetas; no repara salidas ni hace reintentos correctores. Las salidas inválidas siguen en el denominador.



<!-- validacion-fewshot -->
## Selección del prompt y evaluación final

He comparado el prompt básico y dos configuraciones few-shot sobre los 30 casos de validación. Los ejemplos proceden exclusivamente de train. He elegido la configuración con mayor acierto conjunto; los desempates se resuelven por esquema válido y después por menor número de ejemplos. El criterio quedó registrado antes de ejecutar la comparación.

| Prompt | Casos | Categoría | Prioridad | Ambas |
|---|---:|---:|---:|---:|
| base_validacion | 30 | 14/30 | 5/30 | 3/30 |
| cuatro_ejemplos | 30 | 20/30 | 17/30 | 13/30 |
| seis_ejemplos | 30 | 20/30 | 18/30 | 13/30 |

Configuración elegida: **cuatro_ejemplos**, con 4 ejemplos (TR-001, TR-061, TR-121, TR-181). La elección quedó fijada el `2026-12-12T12:06:03.960273+00:00` y no se cambió al evaluar test.

Para separar esta selección de una evaluación preliminar ya observada, he usado una reserva nueva de 30 casos sintéticos. Se creó el `2026-12-12T12:06:04.450499+00:00`, después de fijar el prompt. La comparación preliminar está archivada fuera del ZIP. Los nuevos casos conservan la misma tarea, categorías y prioridades; su diversidad sigue siendo limitada.

He mantenido sin cambios los 240 ejemplos de train, los 30 de validación y el adaptador entrenado. No he buscado hiperparámetros ni reentrenado a partir del test. El registro del entrenamiento conserva el manifiesto del ensayo en que se entrenó; el manifiesto actual identifica la selección few-shot y la reserva final. Los hashes de train y validación coinciden en ambos.

Evidencias: `resultados/validacion_fewshot/plan_previo.json`, las 90 salidas de validación, `seleccion_congelada.json` y `resultados/reserva_test.json`. El test final se usa una sola vez por condición; se conservan también las respuestas incorrectas.
<!-- /validacion-fewshot -->

<!-- publicacion-hf -->
## Publicación y recarga desde Hugging Face

He publicado el adaptador en [Hugging Face](https://huggingface.co/jjimnz11/s7-qwen-soporte) y he comprobado su recarga desde el Hub. La comprobación descargó el commit `fc842c2b6bd7635c560a7be9105585869fe4bcaa` y generó una respuesta con el adaptador descargado.

Repositorio: `jjimnz11/s7-qwen-soporte`. Visibilidad actual: pública.

Consulta de comprobación: «Tengo un cargo duplicado en mi matrícula.»

Respuesta original:

```json
{"categoria": "facturacion", "prioridad": "media", "respuesta": "Indica el concepto y la fecha del pago para revisar la incidencia de facturación."}
```

La evidencia de la recarga está en `material/evidencias/huggingface-recarga.json`. La visibilidad actual y su comprobación están en `material/evidencias/huggingface-visibilidad.json`.
<!-- /publicacion-hf -->
