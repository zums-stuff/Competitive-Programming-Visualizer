import pygame
import os
import sys
import copy
from renderer import VisualizerEngine
from parser import TraceParser

def main():
    # Ventana de 1200x600 para separar memoria (800) de código (400)
    engine = VisualizerEngine(width=1200, height=600)
    
    trace_path = os.path.join(os.getcwd(), "trace.txt")
    parser = TraceParser(trace_path)
    instructions = parser.parse_file()
    
    source_path = os.path.join(os.getcwd(), "core", "examples", "binary_search.cpp")
    source_code_lines = []
    if os.path.exists(source_path):
        with open(source_path, 'r') as f:
            source_code_lines = f.readlines()

    # --- GENERACIÓN DEL HISTORIAL DE ESTADOS ---
    history = []
    curr_arr = []
    curr_ptrs = {}
    curr_target = None
    curr_found = None
    active_line = -1

    # --- GENERACIÓN DEL HISTORIAL DE ESTADOS ---
    history = []
    curr_arr = []
    curr_ptrs = {}
    curr_target = None
    curr_found = None
    active_line = -1

    for inst in instructions:
        cmd = inst["command"]
        args = inst["args"]
        
        # EL CAMBIO CLAVE: Al encontrar una nueva línea, guardamos el estado 
        # acumulado asociado a la línea ANTERIOR (la que los produjo).
        if cmd == "LINE":
            if active_line != -1:
                history.append({
                    "arr": list(curr_arr),
                    "ptrs": dict(curr_ptrs),
                    "target": curr_target,
                    "found": curr_found,
                    "line": active_line # Guardamos la línea que acaba de terminar
                })
            active_line = int(args[0])
            continue

        # Acumulamos los cambios (se verán en el frame de la active_line actual)
        if cmd == "INITIALIZE":
            curr_arr = [int(x) for x in args]
        elif cmd == "SET_TARGET":
            curr_target = int(args[0])
        elif cmd == "UPDATE_POINTER":
            curr_ptrs[args[0]] = int(args[1])
        elif cmd == "FOUND":
            curr_found = int(args[0])

    # Guardar el estado residual final (el desenlace del algoritmo)
    if active_line != -1:
        history.append({
            "arr": list(curr_arr),
            "ptrs": dict(curr_ptrs),
            "target": curr_target,
            "found": curr_found,
            "line": active_line
        })
    elif not history:
        history.append({"arr": curr_arr, "ptrs": curr_ptrs, "target": curr_target, "found": curr_found, "line": -1})

    # Guardar el estado residual final (el desenlace del algoritmo)
    if history or active_line != -1:
        history.append({
            "arr": list(curr_arr),
            "ptrs": dict(curr_ptrs),
            "target": curr_target,
            "found": curr_found,
            "line": active_line
        })
    else:
        # Si el historial está completamente vacío
        history.append({"arr": curr_arr, "ptrs": curr_ptrs, "target": curr_target, "found": curr_found, "line": -1})

    step_idx = 0

    # --- BUCLE DE INTERACCIÓN ---
    while engine.running:
        # Obtener el estado actual del historial
        state = history[step_idx]
        
        # Dibujar
        engine.draw_array(
            state["arr"], 
            state["ptrs"], 
            state["target"], 
            state["found"], 
            source_code_lines, 
            state["line"]
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                engine.running = False
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.KEYDOWN:
                # Flecha Derecha: Siguiente paso
                if event.key == pygame.K_RIGHT:
                    if step_idx < len(history) - 1:
                        step_idx += 1
                
                # Flecha Izquierda: Paso anterior
                elif event.key == pygame.K_LEFT:
                    if step_idx > 0:
                        step_idx -= 1
        
        engine.clock.tick(60)

if __name__ == "__main__":
    main()
