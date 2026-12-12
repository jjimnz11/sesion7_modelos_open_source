"""Crea una reserva de evaluación después de fijar el prompt; no cambia el modelo."""
from pathlib import Path
import json,datetime,hashlib,shutil
R=Path(__file__).resolve().parent
# Casos sintéticos definidos por las reglas del problema, no por predicciones del modelo.
CASES=[
('acceso','media','Mi usuario acepta la clave, pero el sistema de identidad me devuelve al formulario de entrada una y otra vez; no puedo acceder.'),
('acceso','media','He cambiado de teléfono y mi aplicación de autenticación ya no vincula mi cuenta; he quedado fuera de la plataforma.'),
('acceso','media','La invitación a mi cuenta nueva indica que el enlace no es válido y no puedo completar el acceso.'),
('acceso','alta','Ningún integrante del grupo de tarde puede autenticarse: el inicio de sesión rechaza todas nuestras cuentas.'),
('acceso','alta','Después de identificarme con mi usuario aparece el perfil de otra persona, incluida su dirección privada.'),
('acceso','alta','A toda la promoción le han desaparecido los permisos de acceso al aula y nadie puede entrar.'),
('acceso','baja','Puedo entrar con normalidad, pero me gustaría poder activar una llave física como segundo factor de mi cuenta.'),
('acceso','baja','Sigo accediendo correctamente y quiero saber dónde puedo revisar las sesiones abiertas de mi usuario.'),
('facturacion','media','En el recibo de mi inscripción se ha sumado una comisión que no figuraba en el precio que acepté.'),
('facturacion','media','Se ha aplicado a mi tarjeta el importe de una matrícula distinta a la que contraté.'),
('facturacion','media','Me cobraron la cuota mensual, pero en mi cuenta la misma cuota sigue figurando como impagada.'),
('facturacion','media','La factura de mi compra tiene un número fiscal equivocado y necesito solicitar su rectificación.'),
('facturacion','alta','A todos los miembros del grupo nos han cargado una mensualidad adicional que no correspondía.'),
('facturacion','alta','Al consultar mi recibo puedo descargar facturas de terceros con sus direcciones y datos fiscales privados.'),
('facturacion','baja','Antes de inscribirme quiero saber si el precio anunciado incluye los impuestos; aún no he hecho ningún pago.'),
('facturacion','baja','¿Ofrecéis algún descuento por contratar dos cursos juntos? Estoy consultando las tarifas para decidirme.'),
('tecnico','media','Intento guardar mi respuesta en el cuestionario, pero el botón de confirmar se queda bloqueado y no puedo terminarlo.'),
('tecnico','media','El archivo de apuntes se descarga vacío en mi equipo y no puedo leer el contenido que necesito.'),
('tecnico','media','El editor elimina todo lo que escribo al pulsar guardar, así que no consigo entregar mi ejercicio.'),
('tecnico','alta','La sala de la clase en directo devuelve un error de servidor a todo el grupo y nadie puede seguir la sesión.'),
('tecnico','alta','La herramienta de ejercicios ha dejado de responder a toda la promoción; ningún alumno puede enviar su trabajo.'),
('tecnico','alta','Una descarga de recursos del aula incluye un documento con teléfonos privados de otros alumnos que no deberían mostrarse.'),
('tecnico','baja','Los botones del reproductor se superponen un poco al reducir la ventana, pero todos funcionan y puedo seguir la lección.'),
('tecnico','baja','La barra de progreso del vídeo muestra un porcentaje erróneo, aunque el vídeo se reproduce entero sin bloquearse.'),
('consulta','baja','¿En qué fecha está prevista la sesión de bienvenida del siguiente grupo?'),
('consulta','baja','Me gustaría saber si habrá una sesión de orientación profesional al finalizar el programa.'),
('consulta','baja','¿Se entrega algún justificante de asistencia a las sesiones en directo?'),
('consulta','baja','¿Qué libros recomendáis para repasar los conceptos antes de empezar el programa?'),
('consulta','baja','Gracias por la explicación de hoy, me ha quedado todo claro y no necesito ayuda adicional.'),
('consulta','baja','Necesito ayuda con algo del curso, pero todavía no puedo concretar qué sucede ni dónde ocurre.')]
def main():
 selected=R/'resultados/validacion_fewshot/seleccion_congelada.json'
 choice=json.loads(selected.read_text())
 archive=R/'historico/evaluacion-inicial'
 assert not archive.exists(), 'No sobrescribir el histórico'
 archive.mkdir(parents=True)
 for rel in ['datos/test.jsonl','prompts/fewshot-ids.json','config/experimento-congelado.json','resultados/test','resultados/informe','resultados/comparacion-s7.json','resultados/comparacion-s7.csv','resultados/analisis-errores.json','resultados/evaluacion.log']:
  p=R/rel
  if p.exists():
   dest=archive/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(p),dest)
 # Comprobar que los textos nuevos no duplican train, validación ni el test anterior.
 existing=[]
 for p in [R/'datos/train.jsonl',R/'datos/validacion.jsonl',archive/'datos/test.jsonl']:
  existing.extend(json.loads(s) for s in p.read_text().splitlines())
 seen={' '.join(r['incidencia'].casefold().split()) for r in existing}
 response={r['objetivo']['categoria']:r['objetivo']['respuesta'] for r in existing[:240]}
 rows=[]
 for i,(cat,priority,text) in enumerate(CASES,1):
  normalized=' '.join(text.casefold().split());assert normalized not in seen;seen.add(normalized)
  rows.append({'id':f'RES-{i:02d}','familia':f'reserva-{cat}-{i:02d}','incidencia':text,'objetivo':{'categoria':cat,'prioridad':priority,'respuesta':response[cat]}})
 (R/'datos/test.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 (R/'prompts/fewshot-ids.json').write_text(json.dumps(choice['ids'])+'\n')
 from curso.common import experiment_manifest,validate_splits
 assert validate_splits()=={'train':240,'validacion':30,'test':30}
 manifest=experiment_manifest()
 (R/'config/experimento-congelado.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 rec={'creado_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'motivo':'Reserva nueva para evaluar después de la selección few-shot por validación; comparación inicial conservada como histórico.','seleccion_congelada_sha256':hashlib.sha256(selected.read_bytes()).hexdigest(),'seleccion_congelada_utc':choice['congelado_utc'],'casos':30,'sha256_test':manifest['files']['datos/test.jsonl'],'train_y_validacion_sin_cambios':True,'adaptador_reutilizado_sin_reentrenar':True}
 for split,key in [('train','sha256_train'),('validacion','sha256_validacion')]:assert manifest['files'][f'datos/{split}.jsonl']==choice[key]
 (R/'resultados/reserva_test.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(rec,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
