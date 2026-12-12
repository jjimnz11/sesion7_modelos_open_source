# Comprobación de los requisitos de S7

- [x] Selección del modelo justificada. Evidencia: `README.md e INFORME_ENTREGA.md`.
- [x] Dataset preparado: 240/30/30, sintético y separado. Evidencia: `datos/ y resultados/auditoria.json`.
- [x] Entrenamiento ejecutado y métricas registradas. Evidencia: `modelos/lora-soporte/entrenamiento.json y resultados/entrenamiento.log`.
- [x] Modelo, revisión, OPEN_MODEL_ID y versiones registrados. Evidencia: `.env.example, config/experimento-congelado.json y resultados/versiones-completas.txt`.
- [x] Comparación base, few-shot y LoRA con receta fija. Evidencia: `resultados/test/ y resultados/comparacion-s7.csv`.
- [x] Few-shot elegido mediante validación y fijado antes del test. Evidencia: `resultados/validacion_fewshot/ y resultados/reserva_test.json`.
- [x] Misma plantilla, thinking desactivado y generación común. Evidencia: `curso/qwen.py y scripts/entrenar_lora.py`.
- [x] Sin tokens especiales duplicados. Evidencia: `scripts/entrenar_lora.py: comprobación del prefijo y add_special_tokens=False`.
- [x] Salidas originales sin JSON mode, reparación ni reintentos. Evidencia: `resultados/test/ y curso/common.py:validate_answer`.
- [x] Porcentajes calculados sobre los 30 casos completos. Evidencia: `INFORME_ENTREGA.md y resultados/comparacion-s7.json`.
- [x] Código, datos y protocolo conservados para reutilizar en S8. Evidencia: `datos/, prompts/, config/, scripts/ y curso/`.
- [x] Adaptador publicado con model card y recarga desde el Hub. Evidencia: `README.md del repositorio y material/evidencias/huggingface-recarga.json`.

Los tres puntos iniciales están cubiertos. La comparación final usa la reserva creada después de seleccionar el prompt con validación. Las limitaciones del corpus sintético se describen en el informe.
