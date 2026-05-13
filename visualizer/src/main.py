import pygame
import os
import sys
from renderer import VisualizerEngine
from parser import TraceParser

def main():
    engine = VisualizerEngine(width=1200, height=600)
    
    trace_path = os.path.join(os.getcwd(), "trace.txt")
    parser = TraceParser(trace_path)
    instructions = parser.parse_file()
    
    source_path = os.path.join(os.getcwd(), "core", "examples", "binary_search.cpp")
    source_code_lines = []
    if os.path.exists(source_path):
        with open(source_path, 'r') as f:
            source_code_lines = f.readlines()

    # --- GENERACIÓN DEL HISTORIAL (Sincronización Temporal Corregida) ---
    history = []
    curr_arr, curr_vars, curr_msgs = [], {}, []
    curr_found = None
    pending_removals = [] # NUEVO: Cola de recolección de basura
    active_line = -1

    for inst in instructions:
        cmd, args = inst["command"], inst["args"]
        
        if cmd == "LINE":
            if active_line != -1:
                # 1. Guardamos el fotograma con las variables INTACTAS (mid sigue vivo aquí)
                history.append({
                    "arr": list(curr_arr),
                    "vars": dict(curr_vars),
                    "msgs": list(curr_msgs),
                    "found": curr_found,
                    "line": active_line
                })
            
            # 2. AHORA borramos las variables que murieron en el bloque anterior,
            # para que desaparezcan exactamente al pisar la nueva línea.
            for var in pending_removals:
                curr_vars.pop(var, None)
            pending_removals.clear()

            active_line = int(args[0])
            continue

        if cmd == "INITIALIZE": curr_arr = [int(x) for x in args]
        elif cmd == "UPDATE_VAR": curr_vars[args[0]] = int(args[1])
        elif cmd == "MESSAGE": curr_msgs.append(" ".join(args))
        elif cmd == "FOUND": curr_found = int(args[0])
        elif cmd == "REMOVE_VAR":
            # En lugar de borrarla de inmediato y arruinar el fotograma actual,
            # la ponemos en la cola de muerte para la siguiente línea.
            pending_removals.append(args[0])

    if active_line != -1:
        history.append({
            "arr": list(curr_arr),
            "vars": dict(curr_vars),
            "msgs": list(curr_msgs),
            "found": curr_found,
            "line": active_line
        })

    history = [h for h in history if h["line"] != -1]
    if not history:
        history.append({"arr": [], "vars": {}, "msgs": [], "found": None, "line": -1})

    step_idx = 0

    while engine.running:
        state = history[step_idx]
        is_finished = (step_idx == len(history) - 1)
        
        engine.render_all(
            state["arr"], 
            state["vars"], 
            state["found"], 
            source_code_lines, 
            state["line"],
            state["msgs"],
            is_finished
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                engine.running = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT and step_idx < len(history) - 1:
                    step_idx += 1
                elif event.key == pygame.K_LEFT and step_idx > 0:
                    step_idx -= 1
        
        engine.clock.tick(60)

if __name__ == "__main__":
    main()
