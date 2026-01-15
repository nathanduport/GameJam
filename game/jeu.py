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
        self.intro_frames = load_gif("artwork/intro2.gif", (WIDTH, HEIGHT))
        self.intro_start_time = pygame.time.get_ticks()
        self.intro_duration = len(self.intro_frames) * 100

        # chargement des skins
        self.unit_animations = {}
        for lvl in range(1, 100): 
            try:
                path = f"artwork/lvl{lvl}.gif"
                frames = load_gif(path, (SLOT_SIZE - 20, SLOT_SIZE - 20))
                self.unit_animations[lvl] = frames
            except Exception:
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
            self.bg_dim1 = pygame.Surface((WIDTH, HEIGHT)); self.bg_dim1.fill(COLOR_BG1)
            self.bg_dim2 = pygame.Surface((WIDTH, HEIGHT)); self.bg_dim2.fill(COLOR_BG2)
            
        self.pizza_img = pygame.image.load("artwork/pizza.png").convert_alpha()
        self.pizza_img = pygame.transform.scale(self.pizza_img, (60, 60))
        self.pizza_active_until = 0 
        self.pizza_cost = 50
        
        self.instru_img = pygame.image.load("artwork/instrument.png").convert_alpha()
        self.instru_img = pygame.transform.scale(self.instru_img, (70, 70))
        self.instru_cost = 100
        
        self.floating_texts = []
        self.money = START_MONEY
        self.dimension = 1
        self.slots = [None] * (GRID_COLS * GRID_ROWS)
        self.selected_idx = None
        self.last_income = pygame.time.get_ticks()
        self.max_level = 1
        self.inflation = 0

        # POur le son
        pygame.mixer.init()
        
        # Chargement du son
        try:
            self.money_sound = pygame.mixer.Sound("artwork/money.mp3")
            self.money_sound.set_volume(0.5) # Volume entre 0.0 et 1.0
            self.musique_fond=pygame.mixer.music.load("artwork/musique_fond.mp3")
            self.musique_fond=pygame.mixer.music.play(loops=-1)
            self.musique_fond=pygame.mixer.music.set_volume(0.2)
            self.payement_sound=pygame.mixer.Sound("artwork/pay.mp3")
            self.payement_sound=pygame.mixer.music.set_volume(0.7)
        except:
            print("Son introuvable, vérifie le chemin !")
            self.money_sound = None

    def draw_text_shadow(self, text, font, color, x, y, shadow_offset=2):
        shadow_surf = font.render(text, True, (20, 20, 20))
        self.screen.blit(shadow_surf, (x + shadow_offset, y + shadow_offset))
        text_surf = font.render(text, True, color)
        self.screen.blit(text_surf, (x, y))
    
    def get_shop_level(self):
        return 1 + (self.max_level // 6)

    def get_current_price(self):
        shop_lvl = self.get_shop_level()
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
            self.state = "GAME"; return
        if self.state == "GAME" and self.menu_button_rect.collidepoint(pos):
            self.state = "MENU"; return
        if self.state == "INTRO":
            self.state = "GAME"; return

        # Début du Drag & Drop
        for i in range(len(self.slots)):
            if self.get_slot_rect(i).collidepoint(pos):
                if self.slots[i]:
                    self.selected_idx = i
                return

        if hasattr(self, 'pizza_rect') and self.pizza_rect.collidepoint(pos):
            if self.money >= self.pizza_cost and pygame.time.get_ticks() > self.pizza_active_until:
                self.money -= self.pizza_cost
                self.pizza_cost += 20
                self.pizza_active_until = pygame.time.get_ticks() + 5000 
                return
            
        if hasattr(self, 'instru_rect') and self.instru_rect.collidepoint(pos):
            if self.money >= self.instru_cost:
                empty_slot = next((i for i, s in enumerate(self.slots) if s is None), None)
                if empty_slot is not None:
                    lvl_to_give = max(1, self.max_level - 1)
                    self.slots[empty_slot] = Unit(lvl_to_give)
                    self.money -= self.instru_cost
                    self.instru_cost += 30
                    return
            
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)
        current_cost = self.get_current_price() 
        if buy_rect.collidepoint(pos) and self.money >= current_cost:
            for i in range(len(self.slots)):
                if self.slots[i] is None:
                    lvl_to_buy = self.get_shop_level()
                    self.slots[i] = Unit(lvl_to_buy)
                    self.money -= current_cost
                    self.inflation += 1
                    self.floating_texts.append({'text': "-"+str(current_cost)+"$", 'x': curr_w // 2, 'y': curr_h // 2, 'life': 1500, 'speed': 1, 'color': (255, 50, 50)})
                    break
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


    def handle_release(self, pos):
        if self.selected_idx is not None:
            for i in range(len(self.slots)):
                if self.get_slot_rect(i).collidepoint(pos):
                    self.merge_units(self.selected_idx, i)
                    break
            self.selected_idx = None # On relâche quoi qu'il arrive

    def merge_units(self, from_idx, to_idx):
        if from_idx == to_idx: return
        u1, u2 = self.slots[from_idx], self.slots[to_idx]
        if u2 is None:
            self.slots[to_idx], self.slots[from_idx] = u1, None
        elif u1.level == u2.level:
            new_lvl = u1.level + 1
            self.slots[to_idx] = Unit(new_lvl)
            self.slots[from_idx] = None
            if new_lvl > self.max_level: self.max_level = new_lvl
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
            else: self.state = "GAME"
        else:
            self.draw_game_content() 
            self.menu_button_rect = pygame.Rect(curr_w - 120, 20, 100, 40)
            pygame.draw.rect(self.screen, (100, 100, 100), self.menu_button_rect, border_radius=5)
            txt = "RETOUR" if self.state == "MENU" else "MENU"
            menu_txt = self.font.render(txt, True, (255, 255, 255))
            self.screen.blit(menu_txt, menu_txt.get_rect(center=self.menu_button_rect.center))

            if self.state == "MENU":
                overlay = pygame.Surface((curr_w, curr_h), pygame.SRCALPHA); overlay.fill((0, 0, 0, 200)) 
                self.screen.blit(overlay, (0, 0))
                title = self.font.render("AIDE & BONUS", True, (255, 255, 255))
                self.screen.blit(title, (curr_w // 2 - 80, 50))
                self.screen.blit(self.font.render("Gains : chaque gemme rapporte 1", True, (255, 255, 255)), (50, 120))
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
        bg = pygame.transform.scale(self.bg_dim1 if self.dimension == 1 else self.bg_dim2, (curr_w, curr_h))
        self.screen.blit(bg, (0, 0))

        self.draw_text_shadow(f"Argent: {int(self.money)}$", self.font, (255, 215, 0), 20, 20)
        progress = min((now - self.last_income) / INCOME_DELAY, 1.0)
        pygame.draw.rect(self.screen, (50, 50, 50), (20, 55, 200, 10), border_radius=5)
        if progress > 0: pygame.draw.rect(self.screen, (255, 215, 0), (20, 55, int(200 * progress), 10), border_radius=5)
        
        self.title_font = pygame.font.SysFont("Arial", 55, bold=True)
        self.draw_text_shadow("Dimensional Pulse", self.title_font, (255, 127, 80), curr_w // 2 - 200, 30)

        # Grille
        for i in range(len(self.slots)):
            rect = self.get_slot_rect(i)
            s_color = COLOR_SLOT1 if self.dimension == 1 else COLOR_SLOT2
            pygame.draw.rect(self.screen, s_color, rect, border_radius=12)
            
            unit = self.slots[i]
            if unit and i != self.selected_idx:
                anim_frames = self.unit_animations.get(unit.level)
                if anim_frames:
                    sprite = anim_frames[(now // 80) % len(anim_frames)]
                    self.screen.blit(sprite, sprite.get_rect(center=rect.center))

        if self.selected_idx is not None:
            mouse_pos = pygame.mouse.get_pos()
            unit = self.slots[self.selected_idx]
            anim_frames = self.unit_animations.get(unit.level)
            if anim_frames:
                sprite = anim_frames[(now // 80) % len(anim_frames)]
                self.screen.blit(sprite, sprite.get_rect(center=mouse_pos))

        # Bouton achat dynamique
        cost = self.get_current_price()
        buy_rect = pygame.Rect(curr_w // 4, curr_h - 80, curr_w // 2, 50)
        
        # vérif argent
        if self.money >= cost:
            button_color = (0, 200, 0)
            text_color = (255, 255, 255)
        else: # Si on est pauvre (pas assez argent pour acheter)
            button_color = (60, 60, 60)
            text_color = (150, 150, 150)
            
        pygame.draw.rect(self.screen, button_color, buy_rect, border_radius=10)
        buy_txt = self.font.render(f"Acheter Lvl {self.get_shop_level()} ({cost}$)", True, text_color)
        self.screen.blit(buy_txt, buy_txt.get_rect(center=buy_rect.center))

        # Pizza & Instrument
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
        
        for ft in self.floating_texts[:]: 
            color = (255, 215, 0)
            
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

        
        # Textes Flottants
        for ft in self.floating_texts[:]: 
            alpha_font = self.title_font.render(ft['text'], True, ft.get('color', (255, 215, 0)))
            alpha_font.set_alpha(ft['life']) 
            self.screen.blit(alpha_font, (ft['x'], ft['y']))
            ft['y'] -= ft['speed']; ft['life'] -= 8        
            if ft['life'] <= 0: self.floating_texts.remove(ft)
        
    def run(self):
        while True:
            now = pygame.time.get_ticks()
            if now - self.last_income > INCOME_DELAY:
                mult = (2 if self.dimension == 2 else 1) * (2 if now < self.pizza_active_until else 1)
                
                has_gained_money = False # Pour savoir si on doit jouer le son
                
                for i, unit in enumerate(self.slots):
                    if unit:
                        gain = unit.income * mult
                        self.money += gain
                        has_gained_money = True
                        
                        self.floating_texts.append({
                            'text': f"+{gain}$", 
                            'x': self.get_slot_rect(i).centerx, 
                            'y': self.get_slot_rect(i).y, 
                            'life': 255, 
                            'speed': 1, 
                            'color': (100, 255, 100)
                        })
                
                # Si on gagne de la'rgent : on met le son
                if has_gained_money and self.money_sound:
                    self.money_sound.play()
                    
                self.last_income = now

            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.VIDEORESIZE: self.handle_resize(event.w, event.h)
                if event.type == pygame.MOUSEBUTTONDOWN: self.handle_click(event.pos)
                if event.type == pygame.MOUSEBUTTONUP: self.handle_release(event.pos)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                    if self.state == "GAME": self.dimension = 2 if self.dimension == 1 else 1

            if self.state == "INTRO" and now - self.intro_start_time > self.intro_duration: self.state = "GAME"
            self.draw()
            self.clock.tick(FPS)