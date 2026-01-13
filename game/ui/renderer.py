# game/ui/renderer.py
import pygame
from game.config import *
from game.ui.ui_elements import Button
from game.models.buildings import (
    Building, HotelDeVille, Champ, Ferme, Usine, Marche, Forge, Armurerie, Bar, EmptyPlot
)

class GameRenderer:
    def __init__(self, screen, player, buildings, portal):
        self.screen = screen
        self.player = player
        self.buildings = buildings
        self.portal = portal
        self.font = pygame.font.Font(None, 36)
        
        self.menu_active = False
        self.current_building = None
        self.menu_buttons = []
        
        self.portal_buttons = []

    def close_menu(self):
        self.menu_active = False
        self.current_building = None
        self.menu_buttons = []

    def create_menu_buttons(self, building):
        self.menu_buttons = []
        
        # Bouton fermer en haut à droite du panneau
        close_btn = Button(800, 100, 100, 40, "Fermer", self.close_menu, RED)
        self.menu_buttons.append(close_btn)
        
        if isinstance(building, EmptyPlot):
            self.create_buy_buttons(building)
            return

        # Bouton Upgrade
        upgrade_cost = building.get_upgrade_cost()
        upgrade_text = f"Upgrade (Bois: {upgrade_cost.get('wood', 0)} Or: {upgrade_cost.get('gold', 0)})"
        upgrade_btn = Button(400, 400, 400, 50, upgrade_text, lambda: self.try_upgrade(building), GREEN)
        self.menu_buttons.append(upgrade_btn)
        
        # Boutons spécifiques
        action_y = 500
        if isinstance(building, (Ferme, Usine, Armurerie)):
            action_text = "Action Spéciale" 
            if isinstance(building, Ferme): action_text = "Vendre Nour. (10->5or)"
            if isinstance(building, Usine): action_text = "Craft Comp. (2bois,1fer)"
            if isinstance(building, Armurerie): action_text = "Dres. Troupe (10or, 5food)"
            
            btn = Button(400, action_y, 400, 50, action_text, lambda: self.do_action(building), CYAN)
            self.menu_buttons.append(btn)

        if isinstance(building, Marche):
            # Exemple simple Achat/Vente
            btn_buy = Button(400, action_y, 190, 50, "Acheter Bois (50 Or)", lambda: building.buy(self.player, "wood", 50), YELLOW)
            btn_sell = Button(610, action_y, 190, 50, "Vendre Bois (25 Or)", lambda: building.sell(self.player, "wood", 25), YELLOW)
            self.menu_buttons.append(btn_buy)
            self.menu_buttons.append(btn_sell)

    def create_buy_buttons(self, empty_plot):
        """Affiche les options de construction sur le terrain vide."""
        # Liste des batiments achetables
        # Nom, Classe, ParamsSup, Coût
        buy_options = [
            ("Champ (Ble)", Champ, {"resource_type": "food"}),
            ("Champ (Bois)", Champ, {"resource_type": "wood"}),
            ("Ferme", Ferme, {}),
            ("Usine", Usine, {}),
            ("Marche", Marche, {}),
            ("Forge", Forge, {}),
            ("Armurerie", Armurerie, {}),
            ("Bar", Bar, {}),
        ]
        
        start_y = 150
        for i, (name, cls, params) in enumerate(buy_options):
            cost = cls.build_cost
            label = f"{name} - {cost} Or"
            
            # Lambda avec capture de valeur par défaut pour eviter le problème de closure dans la boucle
            callback = lambda c=cls, p=params, plot=empty_plot: self.buy_building(c, p, plot)
            
            # Positionnement sur 2 colonnes
            x = 300 if i % 2 == 0 else 600
            y = start_y + (i // 2) * 60
            
            btn = Button(x, y, 280, 50, label, callback, GREEN)
            self.menu_buttons.append(btn)

    def buy_building(self, building_class, params, empty_plot):
        cost = building_class.build_cost
        if self.player.pay({"gold": cost}):
            # Créer la nouvelle instance
            new_b = building_class(empty_plot.rect.x, empty_plot.rect.y, **params)
            
            # Remplacer dans la liste principale
            # (Note: self.buildings est une ref à la liste de main.py)
            index = self.buildings.index(empty_plot)
            self.buildings[index] = new_b
            
            print(f"Bâtiment {new_b.name} construit !")
            self.close_menu()
        else:
            print("Pas assez d'or !")

    def try_upgrade(self, building):
        building.upgrade(self.player)
        self.close_menu() # Refresh UI simple
        self.open_menu(building) 

    def do_action(self, building):
        res = building.action(self.player)
        print(res)

    def open_menu(self, building):
        self.current_building = building
        self.menu_active = True
        self.create_menu_buttons(building)

    def handle_events(self, event):
        if self.menu_active:
            for btn in self.menu_buttons:
                if btn.handle_event(event):
                    return True
        else:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    for b in self.buildings:
                        if b.rect.collidepoint(event.pos):
                            self.open_menu(b)
                            return True
                    
                    portal_rect = pygame.Rect(SCREEN_WIDTH - 220, SCREEN_HEIGHT - 120, 200, 100)
                    if portal_rect.collidepoint(event.pos):
                        self.trigger_raid()
        return False

    def trigger_raid(self):
        success, msg, rewards = self.portal.raid(self.player, 5)
        print(f"RAID: {msg} REWARDS: {rewards}")

    def draw(self):
        self.screen.fill(BLACK)
        
        if self.menu_active:
            self.draw_menu()
        else:
            self.draw_city()
            self.draw_hud()
            
        pygame.display.flip()

    def draw_city(self):
        for b in self.buildings:
            pygame.draw.rect(self.screen, b.color, b.rect)
            
            # Nom batiment
            display_name = b.name
            if isinstance(b, EmptyPlot):
                display_name = "Vide"
            
            name_surf = pygame.font.Font(None, 20).render(display_name, True, BLACK if b.color == WHITE else WHITE)
            name_rect = name_surf.get_rect(center=b.rect.center)
            self.screen.blit(name_surf, name_rect)

        # Draw Portal Action Area
        portal_rect = pygame.Rect(SCREEN_WIDTH - 220, SCREEN_HEIGHT - 120, 200, 100)
        pygame.draw.rect(self.screen, DARK_GRAY, portal_rect)
        pygame.draw.rect(self.screen, RED, portal_rect, 2)
        txt = self.font.render("LANCER RAID (5 Troupes)", True, RED)
        self.screen.blit(txt, (portal_rect.x + 10, portal_rect.y + 40))


    def draw_menu(self):
        # Fond semi-transparent
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        s.set_alpha(200)
        s.fill((0,0,0))
        self.screen.blit(s, (0,0))
        
        # Titre
        title_text = self.current_building.name if self.current_building else "Menu"
        title = self.font.render(title_text, True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 50))
        
        desc_text = self.current_building.description if self.current_building else ""
        desc = pygame.font.Font(None, 24).render(desc_text, True, GRAY)
        self.screen.blit(desc, (SCREEN_WIDTH//2 - desc.get_width()//2, 90))

        # Buttons
        for btn in self.menu_buttons:
            btn.draw(self.screen)
            
        self.draw_hud() 

    def draw_hud(self):
        # Bandeau haut
        pygame.draw.rect(self.screen, DARK_GRAY, (0, 0, SCREEN_WIDTH, 40))
        
        x_offset = 10
        spacing = 150
        
        res_text = [
            f"Or: {self.player.inventory['gold']}",
            f"Bois: {self.player.inventory['wood']}",
            f"F: {self.player.inventory['iron']}",
            f"Nour.: {self.player.inventory['food']}",
            f"Comp.: {self.player.inventory['components']}",
            f"Troupes: {self.player.troops}/{self.player.max_troops}",
            f"Arme: {self.player.current_weapon_level}"
        ]
        
        font = pygame.font.Font(None, 24)
        for txt in res_text:
            surf = font.render(txt, True, WHITE)
            self.screen.blit(surf, (x_offset, 10))
            x_offset += spacing
