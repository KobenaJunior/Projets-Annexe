import pygame
import math

WIDTH, HEIGHT = 900, 900
FPS = 60

# Couleurs 
BG_COLOR = (12, 13, 18)       # Bleu nuit sombre
CIRCLE_OUTER = (40, 60, 90)   # Bleu profond
CIRCLE_INNER = (240, 130, 40) # Orange
TEXT_COLOR = (245, 245, 250)  # Blanc
HIGHLIGHT = (255, 210, 80)    # Jaune doré pour la sélection
BTN_BG = (30, 40, 60)         # Fond du bouton
BTN_ACTIVE = (40, 180, 120)   # Vert pour le mode sélectionné

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

class CaesarWheel:
    def __init__(self, center_x, center_y):
        self.cx = center_x
        self.cy = center_y
        
        # Rayons des cercles
        self.r_outer = 320
        self.r_mid = 250
        self.r_inner = 180
        
        # Variables d'animation
        self.current_angle = 0.0  
        self.target_angle = 0.0   
        
        self.shift = 0 
        self.text = "AVEMARIA"
        self.active_input = False
        self.mode = "CHIFFRER"  # Modes possibles : "CHIFFRER" ou "DÉCHIFFRER"
        
        # Position du bouton mode (Haut Gauche)
        self.btn_rect = pygame.Rect(40, 40, 180, 45)

    def get_letter_under_mouse(self, mouse_pos):
        """Calcule quelle lettre du cercle intérieur est cliquée."""
        dx = mouse_pos[0] - self.cx
        dy = mouse_pos[1] - self.cy
        distance = math.hypot(dx, dy)
        
        if self.r_inner <= distance <= self.r_mid:
            angle_rad = math.atan2(dy, dx)
            angle_deg = math.degrees(angle_rad)
            if angle_deg < 0:
                angle_deg += 360
                
            adjusted_angle = (angle_deg - self.current_angle) % 360
            index = int((adjusted_angle + (360/52)) / (360/26)) % 26
            return ALPHABET[index]
        return None

    def click(self, mouse_pos):
        """Gère les clics"""
        # 1. Clic sur le bouton de sélection du mode
        if self.btn_rect.collidepoint(mouse_pos):
            self.mode = "DÉCHIFFRER" if self.mode == "CHIFFRER" else "CHIFFRER"
            return

        # 2. Clic sur le texte central pour éditer
        dx = mouse_pos[0] - self.cx
        dy = mouse_pos[1] - self.cy
        if math.hypot(dx, dy) < self.r_inner:
            self.active_input = True
            return

        self.active_input = False
        
        # 3. Clic sur les lettres de la roue
        letter = self.get_letter_under_mouse(mouse_pos)
        if letter:
            idx = ALPHABET.index(letter)
            self.shift = (26 - idx) % 26
            self.target_angle = (idx * (360 / 26))

    def update(self):
        """Anime la rotation du cercle de manière fluide."""
        diff = self.target_angle - self.current_angle
        
        if diff > 180: self.current_angle += 360
        elif diff < -180: self.current_angle -= 360
        
        if abs(self.target_angle - self.current_angle) > 0.5:
            self.current_angle += (self.target_angle - self.current_angle) * 0.15
        else:
            self.current_angle = self.target_angle

    def process_text(self):
        """Chiffre ou Déchiffre le texte selon le mode et le décalage."""
        result = ""
        # Si on déchiffre, on applique le décalage inverse (-shift)
        current_shift = self.shift if self.mode == "CHIFFRER" else -self.shift
        
        for char in self.text.upper():
            if char in ALPHABET:
                new_idx = (ALPHABET.index(char) + current_shift) % 26
                result += ALPHABET[new_idx]
            else:
                result += char
        return result

    def draw(self, surface, font, font_big, font_btn):
        # --- DESSIN DU BOUTON DE MODE ---
        pygame.draw.rect(surface, BTN_BG, self.btn_rect, border_radius=8)
        pygame.draw.rect(surface, BTN_ACTIVE, self.btn_rect, width=2, border_radius=8)
        
        btn_txt = font_btn.render(self.mode, True, HIGHLIGHT if self.mode == "CHIFFRER" else BTN_ACTIVE)
        btn_rect_txt = btn_txt.get_rect(center=self.btn_rect.center)
        surface.blit(btn_txt, btn_rect_txt)
        
        # Petit label explicatif au-dessus du bouton
        label_surf = font.render("MODE ACTUEL :", True, (120, 140, 160))
        surface.blit(label_surf, (40, 15))

        # design de la roue
        pygame.draw.circle(surface, CIRCLE_OUTER, (self.cx, self.cy), self.r_outer, 4)
        pygame.draw.circle(surface, CIRCLE_OUTER, (self.cx, self.cy), self.r_mid, 2)
        pygame.draw.circle(surface, CIRCLE_INNER, (self.cx, self.cy), self.r_inner, 4)
        
        # Repère (Axe à Droite / 0°)
        pygame.draw.polygon(surface, HIGHLIGHT, [
            (self.cx + self.r_outer + 15, self.cy),
            (self.cx + self.r_outer + 5, self.cy - 8),
            (self.cx + self.r_outer + 5, self.cy + 8)
        ])

        # Cercle Extérieur (Fixe)
        for i, letter in enumerate(ALPHABET):
            angle = math.radians(i * (360 / 26))
            r_text = (self.r_outer + self.r_mid) / 2
            tx = self.cx + r_text * math.cos(angle)
            ty = self.cy + r_text * math.sin(angle)
            
            txt_surf = font.render(letter, True, TEXT_COLOR)
            txt_rect = txt_surf.get_rect(center=(tx, ty))
            surface.blit(txt_surf, txt_rect)

        # Cercle Intérieur (Mobile)
        for i, letter in enumerate(ALPHABET):
            angle = math.radians(i * (360 / 26) + self.current_angle)
            r_text = (self.r_mid + self.r_inner) / 2
            tx = self.cx + r_text * math.cos(angle)
            ty = self.cy + r_text * math.sin(angle)
            
            color = HIGHLIGHT if (i == (26 - self.shift) % 26 and self.current_angle == self.target_angle) else TEXT_COLOR
            txt_surf = font.render(letter, True, color)
            txt_rect = txt_surf.get_rect(center=(tx, ty))
            surface.blit(txt_surf, txt_rect)

        # texte centrale
        box_color = HIGHLIGHT if self.active_input else CIRCLE_OUTER
        pygame.draw.circle(surface, box_color, (self.cx, self.cy), self.r_inner - 10, 2)
        
        display_text = self.process_text()
        center_surf = font_big.render(display_text, True, TEXT_COLOR)
        center_rect = center_surf.get_rect(center=(self.cx, self.cy))
        surface.blit(center_surf, center_rect)
        
        info_surf = font.render(f"Clé de décalage : {self.shift}", True, HIGHLIGHT)
        surface.blit(info_surf, (self.cx - info_surf.get_width()//2, self.cy + 50))

# main
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chiffre de César Pro : Chiffrer / Déchiffrer")
clock = pygame.time.Clock()

font_letters = pygame.font.SysFont("Arial", 22, bold=True)
font_center = pygame.font.SysFont("Arial", 42, bold=True)
font_button = pygame.font.SysFont("Arial", 18, bold=True)

wheel = CaesarWheel(WIDTH // 2, HEIGHT // 2)
running = True

while running:
    screen.fill(BG_COLOR)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                wheel.click(event.pos)
                
        elif event.type == pygame.KEYDOWN and wheel.active_input:
            if event.key == pygame.K_BACKSPACE:
                wheel.text = wheel.text[:-1]
            else:
                if event.unicode.upper() in ALPHABET and len(wheel.text) < 12:
                    wheel.text += event.unicode.upper()

    wheel.update()
    wheel.draw(screen, font_letters, font_center, font_button)
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
