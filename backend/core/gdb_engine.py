import subprocess
import os
from pygdbmi.gdbcontroller import GdbController
from pygdbmi.constants import GdbTimeoutError
from backend.utils.parsers import clean_and_parse

class TraceGenerator:
    def __init__(self, cpp_file):
        self.cpp_file = cpp_file
        self.bin_file = cpp_file.replace(".cpp", ".out")
        self.gdbmi = None
        self.garbage_memory = {}

    def compile(self):
        print(f"[*] Compilando {self.cpp_file}...")
        subprocess.run(["g++", "-g", "-O0", self.cpp_file, "-o", self.bin_file], check=True)

    def generate_trace(self, input_file=None, metadata=None):
        trace = []
        self.gdbmi = GdbController()
        self.gdbmi.write(f'-file-exec-and-symbols {self.bin_file}')
        self.gdbmi.write('-break-insert main')
        
        args_cmd = ""
        if input_file and os.path.exists(input_file):
            args_cmd += f"< {input_file} "
        args_cmd += "> workspace_output.txt"
        
        self.gdbmi.write(f'-gdb-set args {args_cmd}')
        
        # Nos aseguramos de esperar a que llegue al main antes de pedir memoria
        self.gdbmi.write('-exec-run', timeout_sec=0.5)
        
        with open("workspace_output.txt", "w") as f:
            f.write("")
            
        self.garbage_memory = self._fetch_all_locals()
        
        trace.append({
            "step": 0,
            "line": None,
            "locals": self._get_clean_locals(),
            "stdout": "",
            "metadata": metadata
        })

        steps = 0
        MAX_STEPS = 250 

        print("[*] Preprocesando traza...")

        while steps < MAX_STEPS:
            responses = []
            
            # EL FIX: Guardamos la respuesta inmediata del comando
            try:
                resp = self.gdbmi.write('-exec-next', timeout_sec=0.2)
                responses.extend(resp)
            except GdbTimeoutError:
                pass

            stopped = False
            exited = False
            
            # Revisamos primero si GDB ya respondió en la llamada anterior
            for r in responses:
                if r.get('message') == 'stopped':
                    stopped = True
                    if r.get('payload', {}).get('reason') in ['exited-normally', 'exited']:
                        exited = True
                    break

            # Si no respondió de inmediato, hacemos el polling ultrarrápido
            wait_attempts = 0
            while not stopped and wait_attempts < 10:
                try:
                    poll_res = self.gdbmi.get_gdb_response(timeout_sec=0.1)
                    responses.extend(poll_res)
                    for r in poll_res:
                        if r.get('message') == 'stopped':
                            stopped = True
                            if r.get('payload', {}).get('reason') in ['exited-normally', 'exited']:
                                exited = True
                            break
                except GdbTimeoutError:
                    pass
                wait_attempts += 1
            
            if exited:
                break
            
            if not stopped:
                print(f"[!] Freno de emergencia: GDB atascado en paso {steps}.")
                break

            current_line = None
            try:
                frame_res = self.gdbmi.write('-stack-info-frame', timeout_sec=0.2)
                for r in frame_res:
                    if r.get('message') == 'done' and 'frame' in r.get('payload', {}):
                        f = r['payload']['frame']
                        if self.cpp_file in f.get('file', '') or self.cpp_file in f.get('fullname', ''):
                            current_line = int(f.get('line', 0))
            except Exception:
                pass

            if current_line is not None:
                new_locals = self._get_clean_locals()
                
                try:
                    self.gdbmi.write('-data-evaluate-expression "(int)fflush(0)"', timeout_sec=0.1)
                except Exception: pass
                
                current_stdout = ""
                if os.path.exists("workspace_output.txt"):
                    with open("workspace_output.txt", "r") as f:
                        current_stdout = f.read()

                # Compresión / Replace-in-place
                if len(trace) > 0 and trace[-1]["line"] == current_line:
                    trace[-1]["locals"] = new_locals
                    trace[-1]["stdout"] = current_stdout
                else:
                    trace.append({
                        "step": len(trace),
                        "line": current_line,
                        "locals": new_locals,
                        "stdout": current_stdout,
                        "metadata": metadata
                    })
                    steps += 1
            else:
                steps += 1

        self.quit()
        return trace

    def _fetch_all_locals(self):
        try:
            responses = self.gdbmi.write('-stack-list-variables 1', timeout_sec=0.1)
        except Exception:
            return {}
            
        snapshot = {}
        for res in responses:
            if res.get('message') == 'done' and 'variables' in res.get('payload', {}):
                for var in res['payload']['variables']:
                    snapshot[var['name']] = clean_and_parse(var.get('value', ''))
        return snapshot

    def _get_clean_locals(self):
        current_locals = self._fetch_all_locals()
        clean_locals = {}
        for name, val in current_locals.items():
            if name == 'this': continue 
            if name in self.garbage_memory and self.garbage_memory[name] == val:
                continue
            if isinstance(val, str) and "std::vector" in val and len(val) > 250:
                clean_locals[name] = "[Memoria sin inicializar]"
                continue
            clean_locals[name] = val
        return clean_locals

    def quit(self):
        if self.gdbmi:
            self.gdbmi.exit()
        if os.path.exists(self.bin_file):
            os.remove(self.bin_file)
