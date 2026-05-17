import subprocess
import os
from pygdbmi.gdbcontroller import GdbController

def parse_gdb_string(s):
    """
    Parser recursivo ultrarrápido puro en Python.
    Convierte el formato crudo de C++ de GDB a tipos nativos.
    Ej: "{x = 10, y = 20}" -> {'x': 10, 'y': 20}
    Ej: "{{1, 2}, {0}}" -> [[1, 2], [0]]
    """
    if not isinstance(s, str): return s
    s = s.strip()
    
    # 1. Limpiar prefijos de contenedores (ej: "std::vector of length 3 = {...}")
    if '=' in s and not s.startswith('{'):
        s = s.split('=', 1)[1].strip()

    # 2. Casos base: Tipos primitivos
    if s == 'true': return True
    if s == 'false': return False
    try: return int(s)
    except ValueError: pass
    try: return float(s)
    except ValueError: pass

    # 3. Si no es un contenedor {...}, lo devolvemos como string
    if not s.startswith('{') or not s.endswith('}'):
        return s.strip("'\"")

    # 4. Es un contenedor {...}. Vamos a tokenizarlo respetando anidaciones.
    content = s[1:-1].strip()
    if not content:
        return []

    elements = []
    depth = 0
    current = []
    for char in content:
        if char == '{':
            depth += 1
            current.append(char)
        elif char == '}':
            depth -= 1
            current.append(char)
        elif char == ',' and depth == 0:
            elements.append(''.join(current).strip())
            current = []
        else:
            current.append(char)
    if current:
        elements.append(''.join(current).strip())

    # 5. Determinar si es un Struct/Clase (Diccionario) o un Arreglo (Lista)
    # Si todos los elementos tienen un signo '=' en el nivel 0, es un Struct
    is_dict = len(elements) > 0 and all('=' in e for e in elements if e)

    if is_dict:
        res = {}
        for e in elements:
            if not e: continue
            k, v = e.split('=', 1)
            k = k.strip()
            v_parsed = parse_gdb_string(v)
            
            # Aplanar modificadores de acceso automáticamente
            if k in ['public', 'private', 'protected'] and isinstance(v_parsed, dict):
                res.update(v_parsed)
            else:
                res[k] = v_parsed
        return res
    else:
        return [parse_gdb_string(e) for e in elements if e]


class DebuggerSession:
    def __init__(self, cpp_file):
        self.cpp_file = cpp_file
        self.bin_file = cpp_file.replace(".cpp", ".out")
        self.gdbmi = None
        self.running = False
        self.latest_stdout = ""

    def compile(self):
        print(f"[*] Compilando {self.cpp_file} con símbolos de depuración...")
        subprocess.run(["g++", "-g", "-O0", self.cpp_file, "-o", self.bin_file], check=True)

    def start(self, input_file=None):
        self.gdbmi = GdbController()
        self.gdbmi.write(f'-file-exec-and-symbols {self.bin_file}')
        self.gdbmi.write('-break-insert main')
        
        # Si el usuario proporcionó una entrada, redirigimos stdin
        if input_file and os.path.exists(input_file):
            self.gdbmi.write(f'-gdb-set args < {input_file}')
            
        self.gdbmi.write('-exec-run')
        self.running = True
        print("[*] Sesión GDB iniciada y pausada en main().")

    def is_in_user_code(self):
        responses = self.gdbmi.write('-stack-info-frame')
        for res in responses:
            if res.get('message') == 'done' and 'frame' in res.get('payload', {}):
                frame = res['payload']['frame']
                if frame.get('file') == self.cpp_file:
                    return True
        return False

    def step(self):
        if not self.running:
            return False
        
        # Limpiamos el buffer para capturar solo lo impreso en este paso específico
        self.latest_stdout = "" 
        responses = self.gdbmi.write('-exec-next')
        
        for res in responses:
            # Capturar el flujo de salida estándar (stdout) del programa C++
            if res.get('type') == 'target':
                payload_str = res.get('payload', '')
                # A veces GDB escapa los saltos de línea como literales '\\n' o '\\r'
                payload_str = payload_str.replace('\\n', '\n').replace('\\r', '')
                self.latest_stdout += payload_str

            if res.get('message') == 'stopped':
                payload = res.get('payload') or {}
                if payload.get('reason') in ['exited-normally', 'exited']:
                    self.running = False
                    return False
                    
        if not self.is_in_user_code():
            self.running = False
            return False
            
        return True

    def get_locals(self):
        if not self.running:
            return {}
        
        # Una ÚNICA llamada a GDB para obtener todos los valores estructurados
        responses = self.gdbmi.write('-stack-list-variables 1')
        locals_snapshot = {}
        
        for res in responses:
            if res['message'] == 'done' and 'variables' in res.get('payload', {}):
                for var in res['payload']['variables']:
                    name = var['name']
                    raw_value = var.get('value', '')
                    
                    # Ignorar valores masivos de memoria no inicializada
                    if "of length" in raw_value:
                        try:
                            # Extraemos la longitud (ej: "std::vector of length 142444735...")
                            length_str = raw_value.split("length ")[1].split(",")[0]
                            if int(length_str) > 1000:
                                locals_snapshot[name] = "[Memoria no inicializada]"
                                continue
                        except: pass
                    
                    # Parsear la cadena limpia con nuestro parser ultrarrápido
                    locals_snapshot[name] = parse_gdb_string(raw_value)
                    
        return locals_snapshot

    def quit(self):
        if self.gdbmi:
            self.gdbmi.exit()
        if os.path.exists(self.bin_file):
            os.remove(self.bin_file)
        self.running = False
        print("[*] Sesión finalizada y entorno limpio.")


if __name__ == "__main__":
    cpp_code = """
    #include <iostream>
    #include <vector>

    struct Point {
        int x;
        int y;
    };

    int main() {
        int v_simple = 7;
        Point p = {10, 20};
        
        std::vector<std::vector<int>> graph = {
            {1, 2},
            {0},
            {0}
        };

        v_simple = 14; 
        return 0;
    }
    """
    
    test_file = "test_complex.cpp"
    with open(test_file, "w") as f:
        f.write(cpp_code)
        
    session = DebuggerSession(test_file)
    session.compile()
    session.start()
    
    paso = 1
    while session.running:
        print(f"\n--- Paso {paso} ---")
        locales = session.get_locals()
        for nombre, estructura in locales.items():
            print(f"  {nombre}: {estructura} (Tipo Python: {type(estructura).__name__})")
            
        continuar = session.step()
        paso += 1
        if not continuar:
            print("\n[*] El programa finalizó con éxito.")
            break
            
    session.quit()
    if os.path.exists(test_file):
        os.remove(test_file)
