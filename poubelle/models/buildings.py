# game/models/buildings.py
import pygame
from game.config import *

class Building:
    # Coût de construction par défaut (0 = non constructible directement ou gratuit)
    build_cost = 0 

    def __init__(self, name, description, x, y, color):
        self.name = name
        self.description = description
        self.level = 1
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        self.color = color
        self.base_upgrade_cost = {"wood": 50, "gold": 50}

    def get_upgrade_cost(self):
        """Calcule le coût d'amélioration basé sur le niveau."""
        return {k: v * self.level for k, v in self.base_upgrade_cost.items()}

    def upgrade(self, player):
        """Tente d'améliorer le bâtiment."""
        cost = self.get_upgrade_cost()
        if player.pay(cost):
            self.level += 1
            print(f"{self.name} amélioré au niveau {self.level} !")
            return True
        return False
    
    def update(self, player):
        pass

    def action(self, player):
        pass

class EmptyPlot(Building):
    def __init__(self, x, y):
        super().__init__("Terrain Vide", "Construire un bâtiment ici", x, y, (220, 220, 220)) # Light Gray
        self.build_cost = 0

class HotelDeVille(Building):
    def __init__(self, x, y):
        super().__init__("Hotel de Ville", "Centre de gestion", x, y, BLUE)

class Champ(Building):
    build_cost = 50
    def __init__(self, x, y, resource_type="food"):
        self.resource_type = resource_type
        if resource_type == "food":
            name = "Champ (Blé)"
            desc = "Produit de la nourriture"
            color = YELLOW
        else: # wood
            name = "Forêt (Bois)"
            desc = "Produit du bois"
            color = GREEN
            
        super().__init__(name, desc, x, y, color)
        self.last_harvest_time = pygame.time.get_ticks()
        self.harvest_interval = 5000  # 5 secondes

    def update(self, player):
        now = pygame.time.get_ticks()
        if now - self.last_harvest_time > self.harvest_interval:
            production = 10 * self.level
            player.add_resource(self.resource_type, production)
            self.last_harvest_time = now

class Ferme(Building):
    build_cost = 100
    def __init__(self, x, y):
        super().__init__("Ferme", "Stocke animaux et transforme nourriture", x, y, BROWN)
        
    def action(self, player):
        if player.pay({"food": 10}):
            player.add_resource("gold", 5 * self.level)
            return "Vendu 10 nourriture pour de l'or"
        return "Pas assez de nourriture"

class Usine(Building):
    build_cost = 150
    def __init__(self, x, y):
        super().__init__("Usine", "Craft des composants (2 Bois + 1 Fer -> 1 Comp)", x, y, GRAY)

    def action(self, player):
        cost = {"wood": 2, "iron": 1}
        if player.pay(cost):
            player.add_resource("components", 1)
            return "Composant fabriqué"
        return "Ressources insuffisantes"

class Marche(Building):
    build_cost = 200
    def __init__(self, x, y):
        super().__init__("Marche", "Achat/Vente de ressources", x, y, PURPLE)
        
    def buy(self, player, resource, price):
        if player.pay({"gold": price}):
            player.add_resource(resource, 1)
            return True
        return False

    def sell(self, player, resource, price):
        if player.pay({resource: 1}):
            player.add_resource("gold", price)
            return True
        return False

class Forge(Building):
    build_cost = 300
    def __init__(self, x, y):
        super().__init__("Forge", "Débloque des armes", x, y, RED)
    
    def upgrade(self, player):
        if super().upgrade(player):
            weapons = ["Epee", "Lance", "Arc", "Mousquet"]
            if self.level <= len(weapons):
                new_weapon = weapons[self.level - 1]
                player.current_weapon_level = self.level
                print(f"Nouvelle arme débloquée : {new_weapon}")
            return True
        return False

class Armurerie(Building):
    build_cost = 400
    def __init__(self, x, y):
        super().__init__("Armurerie", "Augmente la capacité des troupes", x, y, DARK_GRAY)

    def upgrade(self, player):
        if super().upgrade(player):
            player.max_troops = self.level * 10
            return True
        return False
    
    def action(self, player):
        # Recruter une troupe
        cost = {"gold": 10, "food": 5}
        if player.pay(cost):
            if player.add_troops(1):
                return "Troupe recrutée"
            else:
                player.add_resource("gold", 10) # Refund
                player.add_resource("food", 5)
                return "Max troupes atteint"
        return "Ressources insuffisantes"

class Bar(Building):
    build_cost = 250
    def __init__(self, x, y):
        super().__init__("Bar", "Génère de l'or passivement", x, y, ORANGE)
        self.last_income_time = pygame.time.get_ticks()
        self.interval = 10000 # 10 secondes

    def update(self, player):
        now = pygame.time.get_ticks()
        if now - self.last_income_time > self.interval:
            income = 5 * self.level
            player.add_resource("gold", income)
            self.last_income_time = now
