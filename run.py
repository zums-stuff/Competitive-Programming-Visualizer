import sys
import subprocess
import os

def main():
    if len(sys.argv) < 2:
        print("Uso: python run.py <ruta_al_codigo_cpp>")
        print("Ejemplo: python run.py core/examples/binary_search.cpp")
        sys.exit(1)

    target_cpp = sys.argv[1]

    if not os.path.exists(target_cpp):
        print(f"Error: El archivo {target_cpp} no existe.")
        sys.exit(1)

    print(f"[1/3] Instrumentando y ejecutando {target_cpp} en la sombra...")
    # Llamamos al instrumentador pasando la ruta del archivo
    instrumenter_result = subprocess.run([sys.executable, "transpiler/instrumenter.py", target_cpp])
    
    if instrumenter_result.returncode != 0:
        print("Error en la fase de instrumentación/compilación. Abortando.")
        sys.exit(1)

    print("[2/3] trace.txt generado con éxito.")
    
    print("[3/3] Lanzando visualizador...")
    # Lanzamos Pygame
    subprocess.run([sys.executable, "visualizer/src/main.py"])

if __name__ == "__main__":
    main()
