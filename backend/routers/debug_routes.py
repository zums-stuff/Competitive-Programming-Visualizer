import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.core.gdb_engine import TraceGenerator
from backend.utils.parsers import extract_viz_metadata

router = APIRouter()

class CodePayload(BaseModel):
    code: str
    input_text: str = ""

@router.post("/run-trace")
def run_trace(payload: CodePayload):
    """
    Recibe el código, lo ejecuta completamente y devuelve la historia de estados.
    Endpoint Stateless (No guarda estado en el servidor).
    """
    metadata = extract_viz_metadata(payload.code)
    
    target_file = "workspace_target.cpp"
    with open(target_file, "w") as f:
        f.write(payload.code)
        
    input_file = "input.txt"
    if payload.input_text:
        with open(input_file, "w") as f:
            f.write(payload.input_text)
    elif os.path.exists(input_file):
        os.remove(input_file) 
    
    generator = TraceGenerator(target_file)
    try:
        generator.compile()
        trace = generator.generate_trace(
            input_file=input_file if payload.input_text else None,
            metadata=metadata
        )
        return {"trace": trace}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en compilación o ejecución: {str(e)}")
