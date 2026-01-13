# game/models/player.py
from game.config import INITIAL_RESOURCES

class Player:
    def __init__(self):
        # Inventaire des ressources
        self.inventory = INITIAL_RESOURCES.copy()
        
        # Gestion des troupes et armes
        self.troops = 0
        self.max_troops = 10  # Limite de base, augmentée par l'Armurerie
        
        # Armes débloquées (Niveau 1 par défaut : Épée)
        self.unlocked_weapons = ["Epee"] 
        self.current_weapon_level = 1

    def add_resource(self, resource_name, amount):
        """Ajoute une ressource à l'inventaire."""
        if resource_name in self.inventory:
            self.inventory[resource_name] += amount

    def remove_resource(self, resource_name, amount):
        """Retire une ressource si possible. Retourne True si succès."""
        if resource_name in self.inventory and self.inventory[resource_name] >= amount:
            self.inventory[resource_name] -= amount
            return True
        return False

    def can_afford(self, cost_dict):
        """Vérifie si le joueur a assez de ressources pour un coût donné (dict)."""
        for res, amount in cost_dict.items():
            if self.inventory.get(res, 0) < amount:
                return False
        return True

    def pay(self, cost_dict):
        """Déduit les ressources. Vérifier can_afford avant !"""
        if self.can_afford(cost_dict):
            for res, amount in cost_dict.items():
                self.inventory[res] -= amount
            return True
        return False
    
    def add_troops(self, count):
        if self.troops + count <= self.max_troops:
            self.troops += count
            return True
        return False
