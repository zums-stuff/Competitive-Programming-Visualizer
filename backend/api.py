from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import os
import re

# Añadimos 'backend.' para que Uvicorn encuentre el módulo desde la raíz
from backend.gdb_engine import DebuggerSession, parse_gdb_string

app = FastAPI()

# Mantenemos la sesión viva en la memoria del servidor
current_session = None

class CodePayload(BaseModel):
    code: str
    input_text: str = ""

# Parcheamos la función de parseo
original_parse = parse_gdb_string
def clean_and_parse(s):
    if isinstance(s, str):
        # Elimina cualquier texto como "std::vector of length X =" de la cadena
        s = re.sub(r'(std::vector of length \d+.*?=\s*)', '', s)
    return original_parse(s)

# Importamos el módulo completo también desde backend para el parche
from backend import gdb_engine
gdb_engine.parse_gdb_string = clean_and_parse


@app.post("/start")
def start_session(payload: CodePayload):
    """Recibe código C++, entrada estándar, compila y detiene la ejecución en main()."""
    global current_session
    
    if current_session:
        current_session.quit()
    
    # 1. Guardar el código C++
    target_file = "workspace_target.cpp"
    with open(target_file, "w") as f:
        f.write(payload.code)
        
    # 2. Guardar el caso de prueba (stdin) si existe
    input_file = "input.txt"
    if payload.input_text:
        with open(input_file, "w") as f:
            f.write(payload.input_text)
    elif os.path.exists(input_file):
        os.remove(input_file) # Limpiar entradas anteriores
    
    current_session = DebuggerSession(target_file)
    try:
        current_session.compile()
        current_session.start(input_file=input_file if payload.input_text else None)
        return {
            "status": "started", 
            "locals": current_session.get_locals(),
            "stdout": "" # En el arranque no suele haber impresiones
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/step")
def step_session():
    """Avanza una línea en el código y devuelve el nuevo estado de la memoria."""
    global current_session
    if not current_session or not current_session.running:
        return {"status": "finished", "locals": {}}
    
    continuar = current_session.step()
    if not continuar:
        # Recuperar el último stdout justo antes de salir, por si imprimió algo al final
        final_stdout = current_session.latest_stdout if current_session else ""
        if current_session:
            current_session.quit()
        global current_session
        current_session = None
        return {"status": "finished", "locals": {}, "stdout": final_stdout}
        
    return {
        "status": "running", 
        "locals": current_session.get_locals(),
        "stdout": current_session.latest_stdout # Enviamos lo capturado
    }

@app.post("/stop")
def stop_session():
    """Mata el depurador de emergencia."""
    global current_session
    if current_session:
        current_session.quit()
        current_session = None
    return {"status": "stopped"}
