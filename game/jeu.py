import pygame
import sys
from game.config import *
from game.logic import Unit

class Game:
    def __init__(self):
        pygame.init() # Toujours initialiser avant de charger des images
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Dimensional Merge Idle")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)

        # Chargement des skins
        self.unit_sprites = {}
        for lvl in range(1, 11): 
            try:
                # Cherche lvl1.png, lvl2.png, etc. dans le dossier artwork
                img = pygame.image.load(f"artwork/lvl{lvl}.png").convert_alpha()
                self.unit_sprites[lvl] = pygame.transform.scale(img, (SLOT_SIZE - 20, SLOT_SIZE - 20))
            except:
                # Si l'image n'existe pas, on crée un carré de secours
                fallback = pygame.Surface((SLOT_SIZE - 20, SLOT_SIZE - 20))
                fallback.fill((200, 0, 0)) 
                self.unit_sprites[lvl] = fallback

        # État du jeu
        self.money = START_MONEY
        self.dimension = 1
        self.slots = [None] * (GRID_COLS * GRID_ROWS)
        self.selected_idx = None
        self.last_income = pygame.time.get_ticks()

    def get_slot_rect(self, i):
        curr_w = self.screen.get_width()
        curr_h = self.screen.get_height()
        grid_width = (GRID_COLS * (SLOT_SIZE + GAP)) - GAP
        margin_x = (curr_w - grid_width) // 2
        x = margin_x + (i % GRID_COLS) * (SLOT_SIZE + GAP)
        y = int(curr_h * 0.25) + (i // GRID_COLS) * (SLOT_SIZE + GAP)
        
        return pygame.Rect(x, y, SLOT_SIZE, SLOT_SIZE)

    def handle_click(self, pos):
        for i in range(len(self.slots)):
            if self.get_slot_rect(i).collidepoint(pos):
                if self.selected_idx is None:
                    if self.slots[i]: self.selected_idx = i
                else:
                    self.merge_units(self.selected_idx, i)
                    self.selected_idx = None
                return

        buy_rect = pygame.Rect(WIDTH//4, HEIGHT-80, WIDTH//2, 50)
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
        min_w = 550
        min_h = 800
 
        actual_w = max(new_w, min_w)
        actual_h = max(new_h, min_h)
        
        self.screen = pygame.display.set_mode((actual_w, actual_h), pygame.RESIZABLE)

    def draw(self):
        bg = COLOR_BG1 if self.dimension == 1 else COLOR_BG2
        self.screen.fill(bg)
        curr_w, curr_h = self.screen.get_size()

        # UI Money
        money_txt = self.font.render(f"Argent: {int(self.money)}$", True, (255, 215, 0))
        self.screen.blit(money_txt, (20, 20))
        
        title_font = pygame.font.SysFont("Arial", 48, bold=True)
        title_surf = title_font.render("DIMENSIONAL MERGE IDLE", True, (255, 255, 255))
        shadow_surf = title_font.render("DIMENSIONAL MERGE IDLE", True, (50, 50, 50))

        # 2. Calculer la position (Centré horizontalement, à 50px du haut)
        title_rect = title_surf.get_rect(center=(curr_w // 2, 60))
        shadow_rect = shadow_surf.get_rect(center=(curr_w // 2 + 3, 63)) # Décalage pour l'ombre

        # 3. Afficher
        self.screen.blit(shadow_surf, shadow_rect)
        self.screen.blit(title_surf, title_rect)

        # Dessin Grille
        for i in range(len(self.slots)):
            rect = self.get_slot_rect(i)
            s_color = COLOR_SLOT1 if self.dimension == 1 else COLOR_SLOT2
            if i == self.selected_idx: s_color = (100, 100, 100) # Feedback sélection
            
            pygame.draw.rect(self.screen, s_color, rect, border_radius=12)
            
            unit = self.slots[i]
            if unit:
                # AFFICHAGE DE L'IMAGE AU LIEU DU CERCLE
                sprite = self.unit_sprites.get(unit.level)
                if sprite:
                    # On centre l'image dans le slot
                    sprite_rect = sprite.get_rect(center=rect.center)
                    self.screen.blit(sprite, sprite_rect)
                
                # Petit texte pour le niveau au cas où l'image n'est pas claire
                lvl_txt = self.font.render(f"Lvl {unit.level}", True, (255, 255, 255))
                self.screen.blit(lvl_txt, (rect.x + 5, rect.y + 5))

        # Bouton Achat
        curr_w, curr_h = self.screen.get_size() # On récupère la taille actuelle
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