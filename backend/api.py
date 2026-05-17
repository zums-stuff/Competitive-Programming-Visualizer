from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import os
import re

# Importamos tu motor exacto
from gdb_engine import DebuggerSession, parse_gdb_string

app = FastAPI()

# Mantenemos la sesión viva en la memoria del servidor
current_session = None

class CodePayload(BaseModel):
    code: str

# Parcheamos la función de parseo de gdb_engine para limpiar metadatos de vectores anidados
original_parse = parse_gdb_string
def clean_and_parse(s):
    if isinstance(s, str):
        # Elimina cualquier texto como "std::vector of length X =" de la cadena
        s = re.sub(r'(std::vector of length \d+.*?=\s*)', '', s)
    return original_parse(s)

import gdb_engine
gdb_engine.parse_gdb_string = clean_and_parse


@app.post("/start")
def start_session(payload: CodePayload):
    """Recibe código C++, lo compila y detiene la ejecución en main()."""
    global current_session
    
    # Limpiamos sesiones anteriores si las hay
    if current_session:
        current_session.quit()
    
    target_file = "workspace_target.cpp"
    with open(target_file, "w") as f:
        f.write(payload.code)
    
    current_session = DebuggerSession(target_file)
    try:
        current_session.compile()
        current_session.start()
        return {
            "status": "started", 
            "locals": current_session.get_locals()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error de compilación o GDB: {str(e)}")

@app.post("/step")
def step_session():
    """Avanza una línea en el código y devuelve el nuevo estado de la memoria."""
    global current_session
    if not current_session or not current_session.running:
        return {"status": "finished", "locals": {}}
    
    continuar = current_session.step()
    if not continuar:
        current_session.quit()
        current_session = None
        return {"status": "finished", "locals": {}}
        
    return {
        "status": "running", 
        "locals": current_session.get_locals()
    }

@app.post("/stop")
def stop_session():
    """Mata el depurador de emergencia."""
    global current_session
    if current_session:
        current_session.quit()
        current_session = None
    return {"status": "stopped"}
