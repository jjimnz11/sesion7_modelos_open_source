---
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

Adaptador LoRA de `Qwen/Qwen3-0.6B`, revisión `c1899de289a04d12100db370d81485cdf75e47ca`, para devolver categoría, prioridad y respuesta en JSON en español.

## Datos

El modelo base tiene licencia Apache-2.0. La licencia MIT del código se conserva en `LICENSE`.

240 train, 30 validación, 30 test; familias separadas, sin duplicados de texto normalizado entre grupos. Dataset sintético y de diversidad limitada: 40 situaciones de train con seis prefijos. Categorías acceso/facturacion/tecnico/consulta. Prioridades alta/media/baja según el prompt de clasificación.

## Configuración y entorno

```json
{
  "r": 8,
  "lora_alpha": 16,
  "lora_dropout": 0.05,
  "target_modules": [
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj"
  ],
  "epochs": 2,
  "learning_rate": 0.0002,
  "batch_size": 2,
  "gradient_accumulation_steps": 4,
  "seed": 42,
  "max_length": 768
}
```

Versiones de esta ejecución: `{"torch": "2.14.1", "transformers": "5.19.0", "datasets": "5.1.0", "trl": "1.14.0", "peft": "0.21.2", "accelerate": "1.15.0"}`. Dispositivo: mps. Pérdida solo sobre la respuesta, sin usar test para entrenar. Misma plantilla y enable_thinking=False al entrenar y generar. Modo greedy y máximo de 180 tokens.

## Resultados propios

Pérdida media de entrenamiento 0.149967; pérdida final de validación 0.010551. Duración registrada 422.4 segundos.

| Condición | JSON válido | Esquema válido | Categoría | Prioridad | Ambas |
|---|---:|---:|---:|---:|---:|
| qwen_base | 30/30 (100.0 %) | 30/30 (100.0 %) | 13/30 (43.3 %) | 7/30 (23.3 %) | 3/30 (10.0 %) |
| qwen_fewshot | 30/30 (100.0 %) | 30/30 (100.0 %) | 20/30 (66.7 %) | 22/30 (73.3 %) | 15/30 (50.0 %) |
| qwen_lora | 30/30 (100.0 %) | 30/30 (100.0 %) | 28/30 (93.3 %) | 29/30 (96.7 %) | 27/30 (90.0 %) |

## Uso

Cargar el modelo base de la revisión indicada con Transformers y el adaptador con PeftModel.from_pretrained. Usar el tokenizer del modelo base y el prompt de clasificación de la entrega. Para repetir localmente, ejecutar probar_adaptador.py. Los datos no son una base de búsqueda; el adaptador contiene parámetros aprendidos.

## Límites

Práctica educativa: corpus pequeño y sintético; 30 casos no demuestran calidad en producción. Puede generar etiquetas o JSON incorrectos. Las respuestas son sugerencias, no acciones ejecutadas. No se reajustó el sistema después de test. Licencia del modelo base y adaptador: Apache-2.0; código: MIT.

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
