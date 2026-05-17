import subprocess
import os
from pygdbmi.gdbcontroller import GdbController

def main():
    cpp_code = """
    #include <iostream>
    #include <vector>

    int main() {
        int target = 42;
        std::vector<int> arr = {10, 20, 30};
        int b = 99;
        
        target = target * 2; // Breakpoint aquí
        
        return 0;
    }
    """

    cpp_file = "test_target.cpp"
    bin_file = "test_target.out"
    
    with open(cpp_file, "w") as f:
        f.write(cpp_code)
        
    print("[*] Compilando...")
    subprocess.run(["g++", "-g", "-O0", cpp_file, "-o", bin_file], check=True)

    print("[*] Iniciando GDB/MI...")
    gdbmi = GdbController()
    gdbmi.write(f'-file-exec-and-symbols {bin_file}')
    
    # Ponemos el breakpoint en la línea 10
    gdbmi.write('-break-insert test_target.cpp:10')
    gdbmi.write('-exec-run')

    print("\n[*] Programa pausado. Extrayendo TODAS las variables locales...")
    
    # El argumento '1' le dice a GDB que queremos los nombres Y los valores (all-values)
    responses = gdbmi.write('-stack-list-variables 1')
    
    # Parseamos la respuesta para encontrar la lista de variables
    for res in responses:
        if res['message'] == 'done' and 'variables' in res['payload']:
            variables = res['payload']['variables']
            for var in variables:
                name = var.get('name', 'N/A')
                value = var.get('value', 'N/A')
                print(f"  -> Variable: {name} | Valor crudo de GDB: {value}")

    print("\n[*] Limpiando...")
    gdbmi.exit()
    if os.path.exists(cpp_file): os.remove(cpp_file)
    if os.path.exists(bin_file): os.remove(bin_file)

if __name__ == "__main__":
    main()
