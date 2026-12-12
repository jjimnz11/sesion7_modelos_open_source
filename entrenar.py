"""Ejecuta la configuración fija de entrenamiento, guardando un adaptador nuevo."""
import os,runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('HF_HOME',str(ROOT/'.cache/huggingface'))
os.environ.setdefault('HF_HUB_DISABLE_TELEMETRY','1')
sys.path.insert(0,str(ROOT/'scripts'))
if __name__=='__main__':runpy.run_path(str(ROOT/'scripts/entrenar_lora.py'),run_name='__main__')
