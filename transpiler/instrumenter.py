import os
import sys
import subprocess
from google import genai
from google.genai import types

def clean_llm_output(text: str) -> str:
    text = text.strip()
    if text.startswith("```cpp"):
        text = text[6:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def instrument_code(clean_code: str) -> str:
    # 1. Numerar las líneas estrictamente para evitar el error del macro __LINE__
    numbered_code = ""
    for i, line in enumerate(clean_code.split('\n')):
        numbered_code += f"/*L:{i+1}*/ {line}\n"

    client = genai.Client() 
    
    system_instruction = """
    Eres un analizador estático de C++ para Programación Competitiva. 
    Tu única tarea es instrumentar el código con una clase Logger.

    REGLAS ESTRICTAS DE FIRMAS DE FUNCIONES:
    - logger.init_array(vector); -> ¡SOLO 1 ARGUMENTO! Pasa el vector.
    - logger.set_target(valor); -> ¡SOLO 1 ARGUMENTO! Pasa el valor.
    - logger.update_pointer("nombre", valor); -> 2 ARGUMENTOS. String y valor.
    - logger.found(indice); -> 1 ARGUMENTO.
    - logger.update_line(entero); -> 1 ARGUMENTO.

    INSTRUCCIONES DE FLUJO:
    1. CABECERA: Agrega `#include "../../transpiler/include/logger.hpp"` al inicio.
    2. INICIO: Instancia `Logger logger("trace.txt");` al principio de `main`.
    3. ESTADO: Inyecta `logger.init_array` y `logger.set_target` después de inicializar los datos.
    4. PUNTEROS: Inyecta `logger.update_pointer` cada vez que low, high, mid cambien.
    5. ÉXITO (CRÍTICO): Inyecta `logger.found(indice);` justo antes del break o return al encontrar la respuesta.
    6. LÍNEAS (CRÍTICO): SOLO rastrea las líneas dentro de la lógica central (el bucle while y su contenido). IGNORA las líneas de declaración inicial y los couts finales.
       - Bucle: Si ves `/*L:15*/ while(low <= high)`, cambialo a `while( (logger.update_line(15), low <= high) )`
       - If/Else: Inyecta `logger.update_line(X);` usando el entero de /*L:X*/ justo dentro o antes de evaluar el condicional.
       - Asignaciones: Inyecta la línea antes de calcular `mid` o reasignar `low`/`high`.
    7. LIMPIEZA: Elimina TODAS las etiquetas /*L:X*/ en tu respuesta final. Devuelve solo código C++.
    """

    print("      -> Solicitando instrumentación indexada al modelo LLM...")
    response = client.models.generate_content(
        model='gemini-2.5-flash', 
        contents=numbered_code,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.0 
        ),
    )
    
    return clean_llm_output(response.text)

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
        
    target_cpp = sys.argv[1]
    
    with open(target_cpp, "r") as f:
        clean_code = f.read()

    instrumented_code = instrument_code(clean_code)

    dir_name = os.path.dirname(target_cpp)
    base_name = os.path.basename(target_cpp)
    shadow_cpp = os.path.join(dir_name, f".shadow_{base_name}")
    shadow_bin = os.path.join(dir_name, ".shadow_bin")

    try:
        with open(shadow_cpp, "w") as f:
            f.write(instrumented_code)

        print("      -> Compilando binario en la sombra...")
        compile_cmd = ["g++", "-std=c++17", shadow_cpp, "-o", shadow_bin]
        subprocess.run(compile_cmd, check=True, capture_output=True)

        print("      -> Ejecutando algoritmo para extraer estados...")
        subprocess.run([f"./{shadow_bin}"], check=True, capture_output=True)

    except subprocess.CalledProcessError as e:
        print(f"\nError en C++:\n{e.stderr.decode() if e.stderr else e.output.decode()}")
        sys.exit(1)
    finally:
        if os.path.exists(shadow_cpp):
            os.remove(shadow_cpp)
        if os.path.exists(shadow_bin):
            os.remove(shadow_bin)

if __name__ == "__main__":
    main()
