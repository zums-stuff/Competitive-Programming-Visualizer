import pygame
import re

class VisualizerEngine:
    def __init__(self, width: int = 1200, height: int = 600):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Competitive Programming Visualizer")
        
        self.code_font = pygame.font.SysFont("courier", 14)
        self.font = pygame.font.SysFont("courier", 18, bold=True)
        self.large_font = pygame.font.SysFont("courier", 22, bold=True)
        
        self.color_bg = (30, 30, 30)
        self.left_panel_width = 800
        
        # Estado del Scroll
        self.scroll_y = 0 
        self.clock = pygame.time.Clock()
        self.running = True

    def render_all(self, arr: list[int], variables: dict, found_idx: int, source_lines: list[str], active_line: int, current_msgs: list[str], is_finished: bool) -> None:
        self.screen.fill(self.color_bg)
        
        # 1. Variables
        self._draw_variables_panel(variables)
        
        # 2. Operaciones Lógicas (Calcula su propia altura dinámicamente)
        y_curr_op = self._draw_operations_panel(source_lines, active_line, variables, arr)
        
        # 3. Arreglo (Se dibuja dinámicamente debajo de las operaciones)
        if arr:
            self._draw_array_panel(arr, variables, found_idx, start_y_calc=y_curr_op)
            
        # 4. Código Fuente con Auto-Scroll
        if source_lines:
            self._draw_scrollable_code(source_lines, active_line)
            
        # 5. Consola Dinámica
        self._draw_console(current_msgs, is_finished)

        pygame.display.flip()

    def _draw_variables_panel(self, variables: dict):
        pygame.draw.rect(self.screen, (40, 40, 40), (0, 0, self.left_panel_width, 100))
        pygame.draw.line(self.screen, (100, 100, 100), (0, 100), (self.left_panel_width, 100), 2)
        title = self.font.render("Variables en Memoria:", True, (200, 200, 200))
        self.screen.blit(title, (20, 10))
        x_offset, y_offset = 20, 50
        for name, val in variables.items():
            var_text = self.large_font.render(f"{name} = {val}", True, (255, 200, 100))
            self.screen.blit(var_text, (x_offset, y_offset))
            x_offset += 180
            if x_offset > 600:
                x_offset, y_offset = 20, y_offset + 30

    def _draw_operations_panel(self, source_lines: list[str], active_line: int, variables: dict, arr: list[int]) -> int:
        title_surf = self.font.render("Operación Actual:", True, (200, 200, 200))

        surfaces_to_draw = []
        y_curr = 145

        if source_lines and 0 < active_line <= len(source_lines):
            raw_code = source_lines[active_line - 1].strip()
            code_surface = self.large_font.render(raw_code, True, (255, 255, 255))
            surfaces_to_draw.append((code_surface, (20, y_curr)))
            y_curr += 30

            # --- NUEVO: Extraer comentarios para proteger la función eval() ---
            comment_suffix = ""
            code_without_comment = raw_code
            if "//" in code_without_comment:
                parts = code_without_comment.split("//", 1)
                code_without_comment = parts[0].rstrip()
                comment_suffix = " //" + parts[1]

            eval_code_1 = code_without_comment
            rhs_to_eval, lhs_prefix, suffix = "", "", ""
            is_assignment = "=" in code_without_comment and not any(op in code_without_comment for op in ["==", "<=", ">=", "!="])

            if is_assignment:
                parts = code_without_comment.split("=", 1)
                lhs_prefix = parts[0] + "= "
                rhs_to_eval = parts[1].strip().rstrip(';')
                suffix = ";" + comment_suffix # El comentario se añade al final de forma segura
            else:
                match = re.search(r"\((.*)\)", code_without_comment)
                if match:
                    rhs_to_eval = match.group(1)
                    idx_start = code_without_comment.find(rhs_to_eval)
                    lhs_prefix = code_without_comment[:idx_start]
                    suffix = code_without_comment[idx_start + len(rhs_to_eval):] + comment_suffix
                else:
                    rhs_to_eval = code_without_comment.rstrip(';')
                    suffix = (";" if code_without_comment.endswith(';') else "") + comment_suffix

            processed_rhs = rhs_to_eval
            if arr:
                processed_rhs = re.sub(r"\b[a-zA-Z_]\w*\.size\(\)", str(len(arr)), processed_rhs)
            
            for name in sorted(variables.keys(), key=len, reverse=True):
                pattern = r"\b" + re.escape(name) + r"\b"
                processed_rhs = re.sub(pattern, str(variables[name]), processed_rhs)

            if processed_rhs.strip() != rhs_to_eval.strip():
                eval_code_1 = lhs_prefix + processed_rhs + suffix
                surface_1 = self.large_font.render(f"-> {eval_code_1}", True, (150, 200, 255))
                surfaces_to_draw.append((surface_1, (20, y_curr)))
                y_curr += 30

            eval_code_2 = processed_rhs
            has_array_res = False
            matches = re.finditer(r"[a-zA-Z_]\w*\[(\d+)\]", processed_rhs)
            final_RHS_to_draw = processed_rhs

            for match in matches:
                has_array_res = True
                full_match, idx = match.group(0), int(match.group(1))
                if 0 <= idx < len(arr):
                    final_RHS_to_draw = final_RHS_to_draw.replace(full_match, str(arr[idx]))
                    eval_code_2 = eval_code_2.replace(full_match, str(arr[idx]))

            if has_array_res:
                surface_2 = self.large_font.render(f"=> {lhs_prefix}{final_RHS_to_draw}{suffix}", True, (150, 255, 150))
                surfaces_to_draw.append((surface_2, (20, y_curr)))
                y_curr += 30

            # EVALUACIÓN SEGURA
            if any(op in eval_code_2 for op in ["+", "-", "*", "/", "%", "==", "!=", "<", ">", "<=", ">=", "and", "or", "!"]):
                try:
                    clean_expr = re.sub(r"[^0-9\+\-\*\/\(\)\s\%\.\=\!\<\>]", "", eval_code_2)
                    clean_expr = clean_expr.replace("!", "not ").replace("&&", " and ").replace("||", " or ")
                    clean_expr = clean_expr.replace("/", "//") 
                    
                    if clean_expr.strip():
                        result = eval(clean_expr)
                        if isinstance(result, bool):
                            result_str = "Verdadero" if result else "Falso"
                        else:
                            result_str = str(int(result)) if isinstance(result, float) and result.is_integer() else str(result)
                        
                        final_surface = self.large_font.render(f"   {lhs_prefix}{result_str}{suffix}", True, (255, 255, 100))
                        surfaces_to_draw.append((final_surface, (20, y_curr)))
                        y_curr += 30
                except:
                    pass
            
        y_panel_bottom = max(252, y_curr + 15)

        pygame.draw.rect(self.screen, (25, 25, 35), (0, 102, self.left_panel_width, y_panel_bottom - 102))
        pygame.draw.line(self.screen, (100, 100, 100), (0, y_panel_bottom), (self.left_panel_width, y_panel_bottom), 2)
        
        self.screen.blit(title_surf, (20, 115))
        for surf, pos in surfaces_to_draw:
            self.screen.blit(surf, pos)

        return y_panel_bottom
    def _draw_array_panel(self, arr: list[int], variables: dict, found_idx: int, start_y_calc: int):
        num_elements = len(arr)
        box_width = min(60, (self.left_panel_width - 100) // num_elements)
        box_height = 60
        start_x = (self.left_panel_width - (num_elements * box_width)) // 2
        
        # Le damos un padding de 40px por debajo del panel de operaciones
        start_y = start_y_calc + 40 

        low_idx = variables.get("low", 0)
        high_idx = variables.get("high", num_elements - 1)

        for i, val in enumerate(arr):
            is_active = (low_idx <= i <= high_idx)
            
            if found_idx is not None and i == found_idx:
                border_color, text_color = (100, 255, 100), (100, 255, 100)
            else:
                border_color = (200, 200, 200) if is_active else (60, 60, 60)
                text_color = (255, 255, 255) if is_active else (80, 80, 80)
            
            rect = pygame.Rect(start_x + (i * box_width), start_y, box_width, box_height)
            pygame.draw.rect(self.screen, border_color, rect, width=2) 
            
            val_surface = self.font.render(str(val), True, text_color)
            self.screen.blit(val_surface, val_surface.get_rect(center=rect.center))

            idx_surface = self.code_font.render(str(i), True, (150, 150, 150))
            self.screen.blit(idx_surface, idx_surface.get_rect(center=(rect.centerx, rect.top - 15)))

        pointers_by_index = {}
        for name in ["low", "high", "mid"]:
            if name in variables:
                idx = variables[name]
                if 0 <= idx < num_elements:
                    if idx not in pointers_by_index:
                        pointers_by_index[idx] = []
                    pointers_by_index[idx].append(name)

        for idx, names in pointers_by_index.items():
            x_pos = start_x + (idx * box_width) + (box_width // 2)
            for offset, name in enumerate(names):
                y_pos = start_y + box_height + 20 + (offset * 25)
                color_ptr = (255, 100, 100) if (low_idx <= idx <= high_idx) else (80, 80, 80)
                txt_surface = self.font.render(name, True, color_ptr)
                self.screen.blit(txt_surface, txt_surface.get_rect(center=(x_pos, y_pos)))

    def _draw_scrollable_code(self, source_lines: list[str], active_line: int):
        panel_rect = pygame.Rect(800, 0, 400, 450)
        pygame.draw.rect(self.screen, (20, 20, 20), panel_rect)
        pygame.draw.line(self.screen, (100, 100, 100), (800, 0), (800, 450), 2)
        
        line_height = 22
        start_y = 20
        x_offset = 820
        
        if active_line > 0:
            target_y = -((active_line - 10) * line_height)
            self.scroll_y += (target_y - self.scroll_y) * 0.1 

        for i, raw_line in enumerate(source_lines):
            line_num, line_text = i + 1, raw_line.rstrip()
            y_pos = start_y + (i * line_height) + self.scroll_y
            
            if -20 < y_pos < 430:
                if line_num == active_line:
                    pygame.draw.rect(self.screen, (50, 70, 120), (805, y_pos, 390, line_height))
                
                num_surface = self.code_font.render(f"{line_num:3d} |", True, (100, 100, 100))
                self.screen.blit(num_surface, (810, y_pos))
                
                text_color = (255, 255, 255) if line_num != active_line else (150, 255, 150)
                code_surface = self.code_font.render(line_text, True, text_color)
                self.screen.blit(code_surface, (x_offset + 35, y_pos))

    def _draw_console(self, messages: list[str], is_finished: bool):
        pygame.draw.rect(self.screen, (10, 10, 15), (800, 450, 400, 150))
        pygame.draw.line(self.screen, (100, 100, 100), (800, 450), (1200, 450), 2)
        
        term_title = self.font.render("Consola (stdout):", True, (150, 150, 150))
        self.screen.blit(term_title, (810, 460))
        
        for i, m in enumerate(messages[-4:]): 
            color = (150, 255, 150) if is_finished and i == len(messages[-4:]) - 1 else (100, 130, 100)
            msg_surf = self.code_font.render(f"> {m}", True, color)
            self.screen.blit(msg_surf, (815, 490 + (i*20)))
