import pygame # Pour le jeu !!
import sys
from PIL import Image # POur les GIF
from game.config import *
from game.logic import Unit

def load_gif(filename, size):
    pil_image = Image.open(filename)
    frames = []
    try:
        while True:
            frame = pil_image.convert("RGBA")
            pygame_surface = pygame.image.fromstring(frame.tobytes(), frame.size, frame.mode).convert_alpha() 
            frames.append(pygame.transform.scale(pygame_surface, size))
            pil_image.seek(pil_image.tell() + 1)
    except EOFError:
        pass
    return frames

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Dimensional Pulse")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Courier New", 28, bold=True)

        # Video d'INTRO
        self.state = "INTRO"
        self.menu_button_rect = pygame.Rect(0, 0, 100, 40)
        # on charge le vrai GIF converti
        self.intro_frames = load_gif("artwork/intro2.gif", (WIDTH, HEIGHT))
        self.intro_start_time = pygame.time.get_ticks()
        self.intro_duration = len(self.intro_frames) * 100

        # chargement des skins
        self.unit_animations = {}
        for lvl in range(1, 100): # J'ai mis 100 pour être sûr d'avoir de la marge
            try:
                # les frames du gif
                path = f"artwork/lvl{lvl}.gif"
                frames = load_gif(path, (SLOT_SIZE - 20, SLOT_SIZE - 20))
                self.unit_animations[lvl] = frames
            except Exception as e:
                # au cas ou
                fallback = pygame.Surface((SLOT_SIZE - 20, SLOT_SIZE - 20))
                fallback.fill((200, 0, 0)) 
                self.unit_animations[lvl] = [fallback]
        
        #image de fond
        try:
            self.bg_dim1 = pygame.image.load("artwork/fond.jpg").convert()
            self.bg_dim1 = pygame.transform.scale(self.bg_dim1, (WIDTH, HEIGHT))
            
            self.bg_dim2 = pygame.image.load("artwork/fond.jpg").convert()
            self.bg_dim2 = pygame.transform.scale(self.bg_dim2, (WIDTH, HEIGHT))
        except:
            self.bg_dim1 = pygame.Surface((WIDTH, HEIGHT))
            self.bg_dim1.fill(COLOR_BG1)
            self.bg_dim2 = pygame.Surface((WIDTH, HEIGHT))
            self.bg_dim2.fill(COLOR_BG2)
            
        # pizza
        self.pizza_img = pygame.image.load("artwork/pizza.png").convert_alpha()
        self.pizza_img = pygame.transform.scale(self.pizza_img, (60, 60))

        self.pizza_active_until = 0 
        self.pizza_cost = 50
        
        # instrument
        self.instru_img = pygame.image.load("artwork/instrument.png").convert_alpha()
        self.instru_img = pygame.transform.scale(self.instru_img, (70, 70))
        self.instru_cost = 100
        
        #texte flottant
        self.floating_texts = []

        # état du jeu
        self.money = START_MONEY
        self.dimension = 1
        self.slots = [None] * (GRID_COLS * GRID_ROWS)
        self.selected_idx = None
        self.last_income = pygame.time.get_ticks()
        
        # Progression
        self.max_level = 1
        self.inflation = 0
    #ombre d'ecriture stylee
    def draw_text_shadow(self, text, font, color, x, y, shadow_offset=2):
        shadow_surf = font.render(text, True, (20, 20, 20))
        self.screen.blit(shadow_surf, (x + shadow_offset, y + shadow_offset))
        text_surf = font.render(text, True, color)
        self.screen.blit(text_surf, (x, y))
    
    # calcul prix boutique
    def get_shop_level(self):
        return 1 + (self.max_level // 6)

    # NOUVEAU : Calcule le prix actuel
    def get_current_price(self):
        shop_lvl = self.get_shop_level()
        # Prix de base * (3 puissance niveau boutique) + inflation
        # Exemple: Lvl 1 coute 50+inflation. Lvl 2 coute 150+inflation, etc.
        base_price = UNIT_COST * (3 ** (shop_lvl - 1))
        return int(base_price + self.inflation)

    def get_slot_rect(self, i):
        curr_w, curr_h = self.screen.get_size()
        grid_width = (GRID_COLS * (SLOT_SIZE + GAP)) - GAP
        margin_x = (curr_w - grid_width) // 2
        x = margin_x + (i % GRID_COLS) * (SLOT_SIZE + GAP)
        y = int(curr_h * 0.25) + (i // GRID_COLS) * (SLOT_SIZE + GAP)
        return pygame.Rect(x, y, SLOT_SIZE, SLOT_SIZE)

    def handle_click(self, pos):
        curr_w, curr_h = self.screen.get_size()
        self.menu_button_rect = pygame.Rect(curr_w - 120, 20, 100, 40)

        if self.state == "MENU":
            # Si on clique sur le bouton RETOUR OU n'importe où ailleurs
            # on retourne au jeu.
            self.state = "GAME"
            return

        # ouvezrture du menu
        if self.state == "GAME" and self.menu_button_rect.collidepoint(pos):
            self.state = "MENU"
            return

        # intro
        if self.state == "INTRO":
            self.state = "GAME"
            return

        # Gestion des fusions
        for i in range(len(self.slots)):
            if self.get_slot_rect(i).collidepoint(pos):
                if self.selected_idx is None:
                    if self.slots[i]: self.selected_idx = i
                else:
                    self.merge_units(self.selected_idx, i)
                    self.selected_idx = None
                return
        # Gestion Pizza
        if hasattr(self, 'pizza_rect') and self.pizza_rect.collidepoint(pos):
            if self.money >= self.pizza_cost and pygame.time.get_ticks() > self.pizza_active_until:
                self.money -= self.pizza_cost
                self.pizza_cost += 20
                self.pizza_active_until = pygame.time.get_ticks() + 5000 # 5 secondes
                return
            
        # Gestion Instrument
        if hasattr(self, 'instru_rect') and self.instru_rect.collidepoint(pos):
            if self.money >= self.instru_cost:
                empty_slot = None
                for i in range(len(self.slots)):
                    if self.slots[i] is None:
                        empty_slot = i
                        break
                
                if empty_slot is not None:
                    lvl_to_give = max(1, self.max_level - 1)
                    
                    self.slots[empty_slot] = Unit(lvl_to_give)
                    self.money -= self.instru_cost
                    self.instru_cost += 30
                    print(f"Bonus Instrument ! Diamant niveau {lvl_to_give} ajouté.")
                    return
            
        # Gestion Achat
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)
        current_cost = self.get_current_price() # On récupère le prix calculé

        if buy_rect.collidepoint(pos) and self.money >= current_cost:
            for i in range(len(self.slots)):
                if self.slots[i] is None:
                    # On achète le niveau défini par la boutique
                    lvl_to_buy = self.get_shop_level()
                    self.slots[i] = Unit(lvl_to_buy)
                    
                    self.money -= current_cost
                    # l'inflation (la france quoi)
                    self.inflation += 1
                    self.floating_texts.append({
                        'text': "-1$", # J'ai mis -1 pour rigoler sur l'inflation mais tu peux changer
                        'x': curr_w // 2,
                        'y': curr_h // 2,
                        'life': 255, 
                        'speed': 2,
                        'color': (255, 50, 50) # Rouge pour la dépense
                    })
                    break

    def merge_units(self, from_idx, to_idx):
        if from_idx == to_idx: return
        u1, u2 = self.slots[from_idx], self.slots[to_idx]
        if u2 is None:
            self.slots[to_idx], self.slots[from_idx] = u1, None
        elif u1.level == u2.level:
            new_lvl = u1.level + 1
            self.slots[to_idx] = Unit(new_lvl)
            self.slots[from_idx] = None
            
            # Mise à jour du niveau Max atteint
            if new_lvl > self.max_level:
                self.max_level = new_lvl
        else:
            self.slots[to_idx], self.slots[from_idx] = u1, u2
            
    def handle_resize(self, new_w, new_h):
        self.screen = pygame.display.set_mode((max(new_w, 550), max(new_h, 800)), pygame.RESIZABLE)

    def draw(self):
        curr_w, curr_h = self.screen.get_size()
        now = pygame.time.get_ticks()

        if self.state == "INTRO":
            if self.intro_frames:
                elapsed = now - self.intro_start_time
                frame_idx = (elapsed // 100) % len(self.intro_frames)
                frame = pygame.transform.scale(self.intro_frames[frame_idx], (curr_w, curr_h))
                self.screen.blit(frame, (0, 0))
            else:
                self.state = "GAME" # Si pas d'intro, on passe au jeu
        
        else:
            # on dessine le jeu
            self.draw_game_content() 

            # le bouton menu
            self.menu_button_rect = pygame.Rect(curr_w - 120, 20, 100, 40)
            pygame.draw.rect(self.screen, (100, 100, 100), self.menu_button_rect, border_radius=5)
            txt = "RETOUR" if self.state == "MENU" else "MENU"
            menu_txt = self.font.render(txt, True, (255, 255, 255))
            self.screen.blit(menu_txt, menu_txt.get_rect(center=self.menu_button_rect.center))

            # si on est en mode MENU, dessiner l'overlay
            if self.state == "MENU":
                overlay = pygame.Surface((curr_w, curr_h), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 200)) 
                self.screen.blit(overlay, (0, 0))

                title = self.font.render("AIDE & BONUS", True, (255, 255, 255))
                self.screen.blit(title, (curr_w // 2 - 80, 50))
                
                # explications simlples
                self.screen.blit(self.font.render("Gains : chaque gemme rapporte 1", True, (255, 255, 255)), (50, 120))
                
                # Bonus
                pizza_menu_rect = pygame.Rect(50, 200, 40, 40)
                pygame.draw.rect(self.screen, (30, 30, 30), pizza_menu_rect, border_radius=5)
                self.screen.blit(self.pizza_img, pizza_menu_rect)
                self.screen.blit(self.font.render("Manger une pizza double les gains pendant 5s", True, (255, 255, 255)), (140, 210))
                
                inst_menu_rect = pygame.Rect(50, 290, 40, 40)
                pygame.draw.rect(self.screen, (30, 30, 30), inst_menu_rect, border_radius=5)
                self.screen.blit(self.instru_img, inst_menu_rect)
                self.screen.blit(self.font.render("Enchante le mineur et ajoute une gemme", True, (255, 255, 255)), (140, 310))

        pygame.display.flip()
        
    def draw_game_content(self):
        curr_w, curr_h = self.screen.get_size()
        now = pygame.time.get_ticks()

        if self.dimension == 1:
            bg = pygame.transform.scale(self.bg_dim1, (curr_w, curr_h))
        else:
            bg = pygame.transform.scale(self.bg_dim2, (curr_w, curr_h))
        
        self.screen.blit(bg, (0, 0))

        # moneyyy
        self.draw_text_shadow(f"Argent: {int(self.money)}$", self.font, (255, 215, 0), 20, 20)

        # barre de progression des revenus
        now = pygame.time.get_ticks()
        progress = min((now - self.last_income) / INCOME_DELAY, 1.0)
        bar_rect = pygame.Rect(20, 55, 200, 10)
        pygame.draw.rect(self.screen, (50, 50, 50), bar_rect, border_radius=5) # Fond
        if progress > 0:
            pygame.draw.rect(self.screen, (255, 215, 0), (20, 55, int(200 * progress), 10), border_radius=5)
        
        # titre
        self.title_font = pygame.font.SysFont("Arial", 55, bold=True)
        title_surf = self.title_font.render("Dimensional Pulse", True, (255, 127, 80))
        title_rect = title_surf.get_rect(center=(curr_w // 2, 60))
        self.draw_text_shadow("Dimensional Pulse", self.title_font, (255, 127, 80), title_rect.x, title_rect.y)

        # grille
        for i in range(len(self.slots)):
            rect = self.get_slot_rect(i)
            s_color = COLOR_SLOT1 if self.dimension == 1 else COLOR_SLOT2
            if i == self.selected_idx: s_color = (100, 100, 100, 200)
            
            pygame.draw.rect(self.screen, s_color, rect, border_radius=12)
            
            unit = self.slots[i]
            if unit:
                anim_frames = self.unit_animations.get(unit.level)
                if anim_frames:
                    frame_idx = (now // 80) % len(anim_frames)
                    sprite = anim_frames[frame_idx]
                    sprite_rect = sprite.get_rect(center=rect.center)
                    self.screen.blit(sprite, sprite_rect)

        # bouton achat
        shop_lvl = self.get_shop_level()
        cost = self.get_current_price()
        
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)
        pygame.draw.rect(self.screen, (0, 200, 0), buy_rect, border_radius=10)
        # On affiche le niveau qu'on achète dans le bouton
        buy_txt = self.font.render(f"Acheter Lvl {shop_lvl} ({cost}$)", True, (255, 255, 255))
        self.screen.blit(buy_txt, buy_txt.get_rect(center=buy_rect.center))
        
        #pizza 
        self.pizza_rect = pygame.Rect(20, 100, 80, 80)
        pygame.draw.rect(self.screen, (250, 10, 10), self.pizza_rect, border_radius=20)
        pizza_centered_rect = self.pizza_img.get_rect(center=self.pizza_rect.center)
        self.screen.blit(self.pizza_img, pizza_centered_rect)
        if now < self.pizza_active_until:
            time_left = (self.pizza_active_until - now) // 1000
            self.draw_text_shadow(f"{time_left}s", self.font, (215, 215, 0), 30, 185)
        else:
            self.draw_text_shadow(f"{self.pizza_cost}s", self.font, (215, 215, 0), 30, 185)

        #instrument
        
        self.instru_rect = pygame.Rect(20, 250, 80, 80)
        pygame.draw.rect(self.screen, (50, 50, 200), self.instru_rect, border_radius=20)
        instru_centered_rect = self.instru_img.get_rect(center=self.instru_rect.center)
        self.screen.blit(self.instru_img, instru_centered_rect)
        self.draw_text_shadow(f"{self.instru_cost}$", self.font, (215, 215, 0), 30, 335)
        
        # Affichage Textes Flottants
        for ft in self.floating_texts[:]: 
            # Couleur par défaut : Or
            color = ft.get('color', (255, 215, 0))
            
            alpha_font = self.title_font.render(ft['text'], True, color)
            alpha_font.set_alpha(ft['life']) 
            
            shadow_surf = self.title_font.render(ft['text'], True, (20, 20, 20))
            shadow_surf.set_alpha(ft['life'])
            
            self.screen.blit(shadow_surf, (ft['x'] + 2, ft['y'] + 2))
            self.screen.blit(alpha_font, (ft['x'], ft['y']))
            
            ft['y'] -= ft['speed'] 
            ft['life'] -= 8        
            
            if ft['life'] <= 0:
                self.floating_texts.remove(ft)
        
    def run(self):
        while True:
            now = pygame.time.get_ticks()
            
            # Gain d'argent toutes les 5 secondes
            if now - self.last_income > INCOME_DELAY:
                mult = 1 if self.dimension == 1 else 2
                if now < self.pizza_active_until:
                    mult *= 2
                
                # logique de gain
                current_total_gain = 0
                for i in range(len(self.slots)):
                    unit = self.slots[i]
                    if unit:
                        # Calcul du gain de l'unité
                        gain = unit.income * mult
                        current_total_gain += gain
                        
                        # Position de la case
                        rect = self.get_slot_rect(i)
                        
                        # Texte flottant vert
                        self.floating_texts.append({
                            'text': f"+{gain}$",
                            'x': rect.centerx - 20,
                            'y': rect.y - 20,
                            'life': 255, 
                            'speed': 1,
                            'color': (100, 255, 100) # Vert clair pour la moulaga
                        })

                self.money += current_total_gain
                self.last_income = now

            # Gestion des erreurs
            try:
                events = pygame.event.get()
            except:
                pygame.event.clear()
                events = []

            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.VIDEORESIZE:
                    self.handle_resize(event.w, event.h)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                    if self.state == "GAME":
                        self.dimension = 2 if self.dimension == 1 else 1

            # logique du jeu
            if self.state == "INTRO":
                if now - self.intro_start_time > self.intro_duration:
                    self.state = "GAME"

            elif self.state == "GAME":
                pass 

            # le jeu
            self.draw()
            self.clock.tick(FPS)