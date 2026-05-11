import pygame
import sys

class VisualizerEngine:
    def __init__(self, width: int = 800, height: int = 600):
        pygame.font.init()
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

    def draw_array(self, arr: list[int], pointers: dict, target: int = None, found_idx: int = None) -> None:
        self.screen.fill(self.color_bg)
        
        if not arr:
            pygame.display.flip()
            return

        num_elements = len(arr)
        box_width = min(60, (self.width - 100) // num_elements)
        box_height = 60
        start_x = (self.width - (num_elements * box_width)) // 2
        start_y = (self.height // 2) - (box_height // 2)

        # Extraer límites actuales para el oscurecimiento
        # Si los punteros no existen aún, por defecto el rango abarca todo el arreglo
        low_idx = pointers.get("low", 0)
        high_idx = pointers.get("high", num_elements - 1)

        # --- PANEL DE INFORMACIÓN LÓGICA ---
        if target is not None:
            # 1. Mostrar qué estamos buscando
            txt_target = self.font.render(f"Objetivo a buscar: {target}", True, (255, 255, 100))
            self.screen.blit(txt_target, (20, 20))

            # 2. Si ya calculamos 'mid', mostrar la operación y la decisión
            if "mid" in pointers:
                mid_idx = pointers["mid"]
                val_mid = arr[mid_idx]

                # Mostrar cálculo del índice
                txt_calc = self.font.render(f"mid = (low + high) // 2  ->  ({low_idx} + {high_idx}) // 2 = {mid_idx}", True, (150, 200, 255))
                self.screen.blit(txt_calc, (20, 50))

                # Mostrar comparación lógica
                if val_mid == target:
                    res_text = f"arr[{mid_idx}] == {target}. ¡Encontrado!"
                    res_color = (100, 255, 100) # Verde
                elif val_mid < target:
                    res_text = f"arr[{mid_idx}] ({val_mid}) < {target}. Se descarta la mitad izquierda."
                    res_color = (255, 100, 100) # Rojo
                else:
                    res_text = f"arr[{mid_idx}] ({val_mid}) > {target}. Se descarta la mitad derecha."
                    res_color = (255, 100, 100) # Rojo

                txt_res = self.font.render(res_text, True, res_color)
                self.screen.blit(txt_res, (20, 80))

        ## --- DIBUJO DEL ARREGLO CON MÁSCARA DE DESCARTE Y ÉXITO ---
        for i, val in enumerate(arr):
            is_active = (low_idx <= i <= high_idx)
            
            # 1. Prioridad máxima: si es el índice encontrado, pintar de verde
            if found_idx is not None and i == found_idx:
                border_color = (100, 255, 100)  # Verde brillante
                text_color = (100, 255, 100)
            # 2. Si no ha sido encontrado, evaluar si está activo o descartado
            else:
                border_color = (200, 200, 200) if is_active else (60, 60, 60)
                text_color = (255, 255, 255) if is_active else (80, 80, 80)
            
            rect = pygame.Rect(start_x + (i * box_width), start_y, box_width, box_height)
            pygame.draw.rect(self.screen, border_color, rect, width=2) 
            
            text_surface = self.font.render(str(val), True, text_color)
            text_rect = text_surface.get_rect(center=rect.center)
            self.screen.blit(text_surface, text_rect)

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
                # Si el puntero está fuera de rango (como un low obsoleto antes de actualizarse), oscurecerlo
                color_ptr = self.color_pointer if (low_idx <= idx <= high_idx) else (80, 80, 80)
                
                text_surface = self.font.render(name, True, color_ptr)
                text_rect = text_surface.get_rect(center=(x_pos, y_pos))
                self.screen.blit(text_surface, text_rect)

        pygame.display.flip()
