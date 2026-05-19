import re

def parse_gdb_string(s):
    if not isinstance(s, str): return s
    s = s.strip()
    
    if '=' in s and not s.startswith('{'):
        s = s.split('=', 1)[1].strip()

    if s == 'true': return True
    if s == 'false': return False
    try: return int(s)
    except ValueError: pass
    try: return float(s)
    except ValueError: pass

    if not s.startswith('{') or not s.endswith('}'):
        return s.strip("'\"")

    content = s[1:-1].strip()
    if not content: return []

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

    is_dict = len(elements) > 0 and all('=' in e for e in elements if e)

    if is_dict:
        res = {}
        for e in elements:
            if not e: continue
            k, v = e.split('=', 1)
            k = k.strip()
            v_parsed = parse_gdb_string(v)
            if k in ['public', 'private', 'protected'] and isinstance(v_parsed, dict):
                res.update(v_parsed)
            else:
                res[k] = v_parsed
        return res
    else:
        return [parse_gdb_string(e) for e in elements if e]

def clean_and_parse(s):
    if isinstance(s, str):
        # 1. Interceptar vectores vacíos y convertirlos en llaves vacías {}
        s = re.sub(r'std::vector of length 0, capacity \d+', '{}', s)
        
        # 2. Eliminar el prefijo basura de los vectores que SÍ tienen elementos
        s = re.sub(r'(std::vector of length \d+.*?=\s*)', '', s)
        
    return parse_gdb_string(s)

def extract_viz_metadata(code: str):
    """Extrae las anotaciones semánticas del código C++ para el frontend."""
    metadata = {"pointers": {}, "structures": {}}
    for line in code.split('\n'):
        # Extraer punteros lógicos (ej: // @viz pointer v l r mid)
        if '// @viz pointer' in line:
            parts = line.split('pointer')[1].strip().split()
            if len(parts) >= 2:
                array_name = parts[0]
                pointers = parts[1:]
                metadata["pointers"][array_name] = pointers
                
        # Extraer estructuras lógicas (ej: // @viz graph adj)
        elif '// @viz graph' in line:
            parts = line.split('graph')[1].strip().split()
            if len(parts) >= 1:
                graph_name = parts[0]
                metadata["structures"][graph_name] = "graph"
                
    return metadata
