import os

class TraceParser:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def parse_file(self) -> list[dict]:
        instructions = []
        if not os.path.exists(self.filepath):
            print(f"Error: Archivo {self.filepath} no encontrado.")
            return instructions

        with open(self.filepath, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if not parts:
                    continue
                
                command = parts[0]
                args = parts[1:]
                instructions.append({"command": command, "args": args})
                
        return instructions
