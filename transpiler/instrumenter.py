import os
import sys
import subprocess
import time
from google import genai
from google.genai import types
from google.genai import errors

def clean_llm_output(text: str) -> str:
    """Limpia delimitadores de markdown del código devuelto por el LLM."""
    text = text.strip()
    if text.startswith("```cpp"):
        text = text[6:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def instrument_code(clean_code: str) -> str:
    """Solicita al LLM la instrumentación del código C++."""
    # Numeramos las líneas para dar referencia al modelo
    numbered_code = ""
    for i, line in enumerate(clean_code.split('\n')):
        numbered_code += f"/*L:{i+1}*/ {line}\n"

    client = genai.Client()
    
    # Instrucciones precisas para el modelo
    system_instruction = """
    Eres un transpilador de C++ para visualización algorítmica.
    Tu objetivo es inyectar llamadas a un Logger para registrar el rastro de ejecución.

    REGLAS DE ORO (ESTRICTAS):
    1. CABECERA: La primera línea debe ser #include "../../transpiler/include/logger.hpp"
    2. MAIN: La primera línea de main() debe ser Logger logger("trace.txt");
    3. GESTIÓN DE SCOPE (RAII): Inmediatamente después de cada llave de apertura '{', 
       inyecta: Logger::ScopeGuard _sg(logger);
       Esto garantiza que las variables se borren solas al cerrar el bloque '}'.
    4. RASTREO DE LÍNEAS: Inyecta logger.update_line(N); antes de cada línea /*L:N*/.
       En bucles: while( (logger.update_line(N), condicion) )
    5. VARIABLES: Inyecta logger.update_variable("nombre", var); tras cada asignación.
       IMPORTANTE: NO uses update_variable con vectores (std::vector). Solo tipos simples.
    6. ARREGLO: Usa logger.init_array(vector); una vez al inicio para el arreglo principal.
    7. SALIDAS: logger.log_message(msg); antes de cada std::cout.
    8. RESULTADO: logger.found(idx); si se encuentra el valor buscado.

    Devuelve solo el código C++ instrumentado, sin etiquetas /*L:N*/ ni explicaciones.
    """

    max_retries = 3
    model_id = 'gemini-3-flash-preview' # Modelo estable con alta cuota

    for attempt in range(max_retries):
        try:
            print(f"      -> Solicitando instrumentación (Intento {attempt + 1})...")
            response = client.models.generate_content(
                model=model_id,
                contents=numbered_code,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.0
                ),
            )
            return clean_llm_output(response.text)
        except errors.ClientError as e:
            if e.code == 429:
                wait_time = 25
                print(f"      [!] Cuota excedida. Reintentando en {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e

    print("Error: No se pudo obtener respuesta del modelo.")
    sys.exit(1)

def main():
    if len(sys.argv) < 2:
        print("Uso: python instrumenter.py <archivo.cpp>")
        sys.exit(1)
        
    target_cpp = sys.argv[1]
    if not os.path.exists(target_cpp):
        print(f"Error: Archivo {target_cpp} no encontrado.")
        sys.exit(1)
    
    with open(target_cpp, "r") as f:
        clean_code = f.read()

    # 1. Instrumentar
    instrumented_code = instrument_code(clean_code)

    dir_name = os.path.dirname(target_cpp)
    base_name = os.path.basename(target_cpp)
    shadow_cpp = os.path.join(dir_name, f".shadow_{base_name}")
    shadow_bin = os.path.join(dir_name, ".shadow_bin")

    try:
        # 2. Guardar shadow file
        with open(shadow_cpp, "w") as f:
            f.write(instrumented_code)

        print("[1/3] Compilando shadow build (C++17)...")
        # Es fundamental C++17 para las funciones constexpr del logger
        subprocess.run(["g++", "-std=c++17", shadow_cpp, "-o", shadow_bin], check=True, capture_output=True)

        print("[2/3] Ejecutando y capturando rastro...")
        result = subprocess.run([f"./{shadow_bin}"], check=True, capture_output=True, text=True)
        
        # Guardar stdout para la consola del visualizador
        with open(os.path.join(dir_name, "output.txt"), "w") as f:
            f.write(result.stdout)
        
        print("[3/3] Instrumentación exitosa.")

    except subprocess.CalledProcessError as e:
        print(f"\n[!] Error en C++:\n{e.stderr.decode() if e.stderr else e.output.decode()}")
        sys.exit(1)
    finally:
        # Limpiar temporales
        if os.path.exists(shadow_cpp):
            os.remove(shadow_cpp)
        if os.path.exists(shadow_bin):
            os.remove(shadow_bin)

if __name__ == "__main__":
    main()
