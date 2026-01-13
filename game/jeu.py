import pygame
import sys
from PIL import Image # On utilise Pillow pour lire les frames du GIF
from game.config import *
from game.logic import Unit

def load_gif(filename, size):
    """Extrait toutes les frames d'un GIF et les transforme en surfaces Pygame"""
    pil_image = Image.open(filename)
    frames = []
    try:
        while True:
            # Convertir la frame PIL en RGBA pour Pygame
            frame = pil_image.convert("RGBA")
            pygame_surface = pygame.image.fromstring(
                frame.tobytes(), frame.size, frame.mode
            )
            # Redimensionner la frame
            frames.append(pygame.transform.scale(pygame_surface, size))
            pil_image.seek(pil_image.tell() + 1)
    except EOFError:
        pass # Fin du GIF
    return frames

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Dimensional Merge Idle")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)

        # Chargement des skins animés
        self.unit_animations = {}
        for lvl in range(1, 11): 
            try:
                # On charge toutes les frames du GIF
                frames = load_gif(f"artwork/lvl{lvl}.gif", (SLOT_SIZE - 20, SLOT_SIZE - 20))
                self.unit_animations[lvl] = frames
            except:
                # Carré de secours si le GIF n'existe pas
                fallback = pygame.Surface((SLOT_SIZE - 20, SLOT_SIZE - 20))
                fallback.fill((100, 0, 0)) 
                self.unit_animations[lvl] = [fallback]

        # État du jeu
        self.money = START_MONEY
        self.dimension = 1
        self.slots = [None] * (GRID_COLS * GRID_ROWS)
        self.selected_idx = None
        self.last_income = pygame.time.get_ticks()

    def get_slot_rect(self, i):
        curr_w, curr_h = self.screen.get_size()
        grid_width = (GRID_COLS * (SLOT_SIZE + GAP)) - GAP
        margin_x = (curr_w - grid_width) // 2
        x = margin_x + (i % GRID_COLS) * (SLOT_SIZE + GAP)
        y = int(curr_h * 0.25) + (i // GRID_COLS) * (SLOT_SIZE + GAP)
        return pygame.Rect(x, y, SLOT_SIZE, SLOT_SIZE)

    def handle_click(self, pos):
        # On recalcule le buy_rect ici aussi pour le resize
        curr_w, curr_h = self.screen.get_size()
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)

        for i in range(len(self.slots)):
            if self.get_slot_rect(i).collidepoint(pos):
                if self.selected_idx is None:
                    if self.slots[i]: self.selected_idx = i
                else:
                    self.merge_units(self.selected_idx, i)
                    self.selected_idx = None
                return

        if buy_rect.collidepoint(pos) and self.money >= UNIT_COST:
            for i in range(len(self.slots)):
                if self.slots[i] is None:
                    self.slots[i] = Unit(1)
                    self.money -= UNIT_COST
                    break

    def merge_units(self, from_idx, to_idx):
        if from_idx == to_idx: return
        u1, u2 = self.slots[from_idx], self.slots[to_idx]
        if u2 is None:
            self.slots[to_idx], self.slots[from_idx] = u1, None
        elif u1.level == u2.level:
            self.slots[to_idx] = Unit(u1.level + 1)
            self.slots[from_idx] = None
        else:
            self.slots[to_idx], self.slots[from_idx] = u1, u2
            
    def handle_resize(self, new_w, new_h):
        self.screen = pygame.display.set_mode((max(new_w, 550), max(new_h, 800)), pygame.RESIZABLE)

    def draw(self):
        bg = COLOR_BG1 if self.dimension == 1 else COLOR_BG2
        self.screen.fill(bg)
        curr_w, curr_h = self.screen.get_size()

        # UI Money & Title
        money_txt = self.font.render(f"Argent: {int(self.money)}$", True, (255, 215, 0))
        self.screen.blit(money_txt, (20, 20))
        
        title_font = pygame.font.SysFont("Arial", 48, bold=True)
        title_surf = title_font.render("DIMENSIONAL MERGE", True, (255, 255, 255))
        title_rect = title_surf.get_rect(center=(curr_w // 2, 60))
        self.screen.blit(title_surf, title_rect)

        # Dessin Grille
        for i in range(len(self.slots)):
            rect = self.get_slot_rect(i)
            s_color = COLOR_SLOT1 if self.dimension == 1 else COLOR_SLOT2
            if i == self.selected_idx: s_color = (100, 100, 100)
            
            pygame.draw.rect(self.screen, s_color, rect, border_radius=12)
            
            unit = self.slots[i]
            if unit:
                anim_frames = self.unit_animations.get(unit.level)
                if anim_frames:
                    # CALCUL DE LA FRAME ACTUELLE (basé sur le temps)
                    # On change d'image toutes les 100ms environ
                    frame_idx = (pygame.time.get_ticks() // 100) % len(anim_frames)
                    sprite = anim_frames[frame_idx]
                    
                    sprite_rect = sprite.get_rect(center=rect.center)
                    self.screen.blit(sprite, sprite_rect)
                
                lvl_txt = self.font.render(f"Lvl {unit.level}", True, (255, 255, 255))
                self.screen.blit(lvl_txt, (rect.x + 5, rect.y + 5))

        # Bouton Achat
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)
        pygame.draw.rect(self.screen, (0, 200, 0), buy_rect, border_radius=10)
        buy_txt = self.font.render(f"Acheter ({UNIT_COST}$)", True, (255, 255, 255))
        self.screen.blit(buy_txt, buy_txt.get_rect(center=buy_rect.center))

        pygame.display.flip()

    def run(self):
        while True:
            now = pygame.time.get_ticks()
            if now - self.last_income > INCOME_DELAY:
                mult = 1 if self.dimension == 1 else 2
                self.money += sum(u.income for u in self.slots if u) * mult
                self.last_income = now

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.VIDEORESIZE:
                    self.handle_resize(event.w, event.h)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                    self.dimension = 2 if self.dimension == 1 else 1

            self.draw()
            self.clock.tick(FPS)