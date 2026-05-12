import pygame
import sys

class VisualizerEngine:
    def __init__(self, width: int = 800, height: int = 600):
        pygame.font.init()
        self.code_font = pygame.font.SysFont("courier", 14)
        self.font = pygame.font.SysFont(None, 24)
        self.color_pointer = (255, 100, 100) # Rojo claro
        # Inicializar subsistemas de pygame
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Competitive Programming Visualizer")
        
        # Reloj para controlar los FPS
        self.clock = pygame.time.Clock()
        self.running = True

        # Paleta de colores estándar (RGB)
        self.color_bg = (30, 30, 30)       # Gris oscuro
        self.color_bar = (100, 200, 100)   # Verde claro

    def handle_events(self) -> None:
        """Procesa las entradas del usuario (como cerrar la ventana)."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()

    # 1. Agregamos source_code_lines y active_line a los parámetros
    def draw_array(self, arr: list[int], pointers: dict, target: int = None, found_idx: int = None, source_code_lines: list[str] = None, active_line: int = -1) -> None:
        self.screen.fill(self.color_bg)
        
        if not arr:
            pygame.display.flip()
            return

        num_elements = len(arr)

        left_panel_width = 800 
        
        # Cambiamos self.width por left_panel_width en los cálculos
        box_width = min(60, (left_panel_width - 100) // num_elements)
        box_height = 60
        start_x = (left_panel_width - (num_elements * box_width)) // 2
        start_y = (self.height // 2) - (box_height // 2)

        low_idx = pointers.get("low", 0)
        high_idx = pointers.get("high", num_elements - 1)

        # --- PANEL DE INFORMACIÓN LÓGICA ---
        if target is not None:
            txt_target = self.font.render(f"Objetivo a buscar: {target}", True, (255, 255, 100))
            self.screen.blit(txt_target, (20, 20))

            if source_code_lines and 0 < active_line <= len(source_code_lines):
                current_code = source_code_lines[active_line - 1].strip()

                # 1. Lexer Estado A: Evaluación del bucle while (Límites)
                if "while" in current_code:
                    if low_idx <= high_idx:
                        res_text = f"low ({low_idx}) <= high ({high_idx}). El ciclo continúa."
                        res_color = (150, 255, 150) # Verde claro
                    else:
                        res_text = f"low ({low_idx}) > high ({high_idx}). Fin del ciclo."
                        res_color = (255, 100, 100) # Rojo
                    
                    txt_res = self.font.render(res_text, True, res_color)
                    self.screen.blit(txt_res, (20, 80))

                # 2. Lexer Estado B: Evaluaciones que dependen de 'mid'
                elif "mid" in pointers:
                    mid_idx = pointers["mid"]
                    
                    if 0 <= mid_idx < len(arr):
                        val_mid = arr[mid_idx]
                        
                        txt_calc = self.font.render(f"mid = {mid_idx}   |   arr[{mid_idx}] = {val_mid}", True, (150, 200, 255))
                        self.screen.blit(txt_calc, (20, 50))

                        # Verificación de Encontrado (Muestra != si falla)
                        if "==" in current_code:
                            if val_mid == target:
                                res_text = f"arr[{mid_idx}] ({val_mid}) == {target}. ¡Encontrado!"
                                res_color = (100, 255, 100)
                            else:
                                res_text = f"arr[{mid_idx}] ({val_mid}) != {target}. No es igual."
                                res_color = (255, 100, 100)
                            txt_res = self.font.render(res_text, True, res_color)
                            self.screen.blit(txt_res, (20, 80))

                        # Verificación de Descarte Izquierdo (<)
                        elif "<" in current_code:
                            if val_mid < target:
                                res_text = f"arr[{mid_idx}] ({val_mid}) < {target}. Se descarta mitad izquierda."
                                res_color = (150, 255, 150)
                            else:
                                res_text = f"arr[{mid_idx}] ({val_mid}) > {target}. Condición falsa."
                                res_color = (255, 100, 100)
                            txt_res = self.font.render(res_text, True, res_color)
                            self.screen.blit(txt_res, (20, 80))
                            
                        # Verificación de Descarte Derecho (else)
                        elif "else" in current_code:
                            res_text = f"arr[{mid_idx}] ({val_mid}) > {target}. Se descarta mitad derecha."
                            res_color = (150, 255, 150)
                            txt_res = self.font.render(res_text, True, res_color)
                            self.screen.blit(txt_res, (20, 80))


        # --- DIBUJO DEL ARREGLO CON MÁSCARA ---
        for i, val in enumerate(arr):
            is_active = (low_idx <= i <= high_idx)
            
            if found_idx is not None and i == found_idx:
                border_color = (100, 255, 100)  
                text_color = (100, 255, 100)
            else:
                border_color = (200, 200, 200) if is_active else (60, 60, 60)
                text_color = (255, 255, 255) if is_active else (80, 80, 80)
            
            rect = pygame.Rect(start_x + (i * box_width), start_y, box_width, box_height)
            pygame.draw.rect(self.screen, border_color, rect, width=2) 
            
            text_surface = self.font.render(str(val), True, text_color)
            text_rect = text_surface.get_rect(center=rect.center)
            self.screen.blit(text_surface, text_rect)

            idx_surface = self.code_font.render(str(i), True, (120, 120, 120)) # Gris tenue
            # Lo colocamos 15 píxeles arriba del borde superior del rectángulo
            idx_rect = idx_surface.get_rect(center=(rect.centerx, rect.top - 15)) 
            self.screen.blit(idx_surface, idx_rect)

        # --- DIBUJO DE PUNTEROS ---
        pointers_by_index = {}
        for name, idx in pointers.items():
            if 0 <= idx < num_elements:
                if idx not in pointers_by_index:
                    pointers_by_index[idx] = []
                pointers_by_index[idx].append(name)

        for idx, names in pointers_by_index.items():
            x_pos = start_x + (idx * box_width) + (box_width // 2)
            
            for offset, name in enumerate(names):
                y_pos = start_y + box_height + 20 + (offset * 25)
                color_ptr = self.color_pointer if (low_idx <= idx <= high_idx) else (80, 80, 80)
                
                text_surface = self.font.render(name, True, color_ptr)
                text_rect = text_surface.get_rect(center=(x_pos, y_pos))
                self.screen.blit(text_surface, text_rect)

        # --- 2. Dibujamos el panel de código justo antes de actualizar la pantalla ---
        if source_code_lines:
            self.draw_code_panel(source_code_lines, active_line)

        # 3. Solo un flip() al final
        pygame.display.flip()


    def draw_code_panel(self, code_lines: list[str], active_line: int) -> None:
        """Dibuja el panel lateral derecho con el código fuente tipo IDE."""
        # 1. Dibujar el fondo del panel (gris muy oscuro)
        panel_rect = pygame.Rect(800, 0, self.width - 800, self.height)
        pygame.draw.rect(self.screen, (20, 20, 20), panel_rect)
        pygame.draw.line(self.screen, (100, 100, 100), (800, 0), (800, self.height), 2) # Divisor

        if not code_lines:
            return

        # 2. Configurar el desplazamiento (scroll) básico
        line_height = 20
        start_y = 20
        x_offset = 820
        
        # Calcular si necesitamos desplazar el código para que la línea activa sea visible
        # (Para empezar, lo haremos estático, pero esto es clave para algoritmos largos)
        
        for i, raw_line in enumerate(code_lines):
            line_num = i + 1 # Las líneas en C++ empiezan en 1
            line_text = raw_line.rstrip() # Quitar el \n final
            
            y_pos = start_y + (i * line_height)
            
            # Si esta línea sale de la pantalla por abajo, detenemos el renderizado
            if y_pos > self.height - 20:
                break

            # 3. Resaltar la línea activa
            if line_num == active_line:
                # Dibujar un rectángulo azul translúcido detrás de la línea
                highlight_rect = pygame.Rect(801, y_pos, self.width - 802, line_height)
                pygame.draw.rect(self.screen, (50, 70, 120), highlight_rect)
            
            # 4. Renderizar el texto (Número de línea + Código)
            # El número de línea en gris tenue
            num_surface = self.code_font.render(f"{line_num:3d} | ", True, (100, 100, 100))
            self.screen.blit(num_surface, (x_offset, y_pos))
            
            # El código en blanco o verde claro si está activo
            text_color = (255, 255, 255) if line_num != active_line else (150, 255, 150)
            code_surface = self.code_font.render(line_text, True, text_color)
            self.screen.blit(code_surface, (x_offset + 40, y_pos))
