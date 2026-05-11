import pygame
import os
from renderer import VisualizerEngine
from parser import TraceParser

def main():
    engine = VisualizerEngine(width=800, height=600)
    
    trace_path = os.path.join(os.getcwd(), "trace.txt")
    parser = TraceParser(trace_path)
    instructions = parser.parse_file()

    array_state = []
    pointers_state = {}
    target_val = None
    found_idx = None
    
    instruction_idx = 0
    delay_ms = 1000 
    last_update_time = pygame.time.get_ticks()

    while engine.running:
        engine.handle_events()
        
        current_time = pygame.time.get_ticks()
        
        if current_time - last_update_time > delay_ms and instruction_idx < len(instructions):
            inst = instructions[instruction_idx]
            cmd = inst["command"]
            args = inst["args"]
            
            # Un solo bloque para evaluar los comandos
            if cmd == "INITIALIZE":
                array_state = [int(x) for x in args]
                pointers_state.clear()
            elif cmd == "SET_TARGET":
                target_val = int(args[0])
            elif cmd == "UPDATE_POINTER":
                name = args[0]
                idx = int(args[1])
                pointers_state[name] = idx
            elif cmd == "FOUND":
                found_idx = int(args[0])
                
            instruction_idx += 1
            last_update_time = current_time

        # Esta es la línea que debe tener los tres argumentos
        engine.draw_array(array_state, pointers_state, target_val, found_idx)
        
        engine.clock.tick(60)

if __name__ == "__main__":
    main()
