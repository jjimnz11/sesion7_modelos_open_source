# Informe de entrega · S7 · Fine-tuning de Qwen3-0.6B

## Resumen

He entrenado Qwen3-0.6B con LoRA para clasificar incidencias y he comparado tres condiciones: modelo base, few-shot y LoRA. También he comprobado que el adaptador guardado se puede cargar y utilizar de nuevo.

## Elección del modelo

Qwen/Qwen3-0.6B, revisión `c1899de289a04d12100db370d81485cdf75e47ca`. Lo he elegido porque es el modelo previsto para S7, admite LoRA mediante Transformers/PEFT y su tamaño permite entrenar localmente en Apple M4 con 16 GB. Sus pesos tienen licencia Apache-2.0. Que sus pesos sean abiertos no significa que todo su corpus de preentrenamiento sea público.

El modelo base tiene licencia Apache-2.0. La licencia MIT del código se conserva en `LICENSE`.

## Dataset y protocolo

240 ejemplos de train, 30 de validación, 30 de test final y 6 de desarrollo. Train contiene 40 situaciones con seis prefijos: la diversidad es limitada. Los IDs y familias no se envían al modelo. Datos sintéticos sin claves ni información personal. `resultados/auditoria.json` verifica separación, esquema y hashes del protocolo del experimento, que no se ha modificado.

Categorías: acceso, facturacion, tecnico y consulta. Prioridades según `prompts/basico.txt`: alta para impacto colectivo o exposición de datos, media para bloqueo individual o problemas de cobro, baja para consultas o fallos sin bloqueo.

Base y LoRA reciben las mismas instrucciones. He elegido los ejemplos few-shot de train comparando dos propuestas sobre validación y he fijado la elección antes del test final. Misma plantilla con enable_thinking=False, greedy y máximo de 180 tokens. Las salidas se conservan sin reparar, imponer formato ni reintentar. JSON válido, esquema y etiquetas se miden por separado con el validador común; denominador de 30, incluidos los errores.

## Entrenamiento ejecutado

- Fecha registrada (UTC): 2026-12-10T22:13:06Z.
- Hardware: Apple M4, 16 GB; ejecución mps.
- Receta fija: r=8, alpha=16, dropout=0,05, q/k/v/o/gate/up/down, dos épocas, batch 2 y acumulación 4, learning rate 0,0002, semilla 42.
- Pérdida solo sobre la respuesta; el prompt queda enmascarado con -100.
- Duración registrada de entrenamiento y guardado: 422.4 segundos.
- Pérdida media de entrenamiento: 0.149967.
- Pérdida final de validación: 0.010551.

La pérdida de entrenamiento es una media de los pasos, y no equivale a exactitud de clasificación. El historial y las versiones reales están en `modelos/lora-soporte/entrenamiento.json`. El adaptador se guardó con éxito y se recargó en otro proceso; evidencia en `resultados/recarga-local.json`.

## Comparación sobre los 30 casos de test

| Condición | JSON válido | Esquema válido | Categoría | Prioridad | Ambas |
|---|---:|---:|---:|---:|---:|
| qwen_base | 30/30 (100.0 %) | 30/30 (100.0 %) | 13/30 (43.3 %) | 7/30 (23.3 %) | 3/30 (10.0 %) |
| qwen_fewshot | 30/30 (100.0 %) | 30/30 (100.0 %) | 20/30 (66.7 %) | 22/30 (73.3 %) | 15/30 (50.0 %) |
| qwen_lora | 30/30 (100.0 %) | 30/30 (100.0 %) | 28/30 (93.3 %) | 29/30 (96.7 %) | 27/30 (90.0 %) |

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
