# game/models/portal.py
import random
from game.models.buildings import Building

class Portal:
    def __init__(self):
        self.name = "Portail Sombre"
    
    def calculate_win_chance(self, troops, weapon_level):
        """Calcule le % de chance de victoire."""
        # Formule simple : (troupes * niveau_arme * 5) %
        # Exemple : 10 troupes * arme lvl 1 * 5 = 50%
        # Exemple : 10 troupes * arme lvl 2 * 5 = 100%
        chance = troops * weapon_level * 5
        return min(chance, 100)
    
    def raid(self, player, troops_sent):
        """Lance un raid."""
        if troops_sent > player.troops:
            return False, "Pas assez de troupes disponibles", {}

        win_chance = self.calculate_win_chance(troops_sent, player.current_weapon_level)
        roll = random.randint(1, 100)
        
        # Les troupes sont perdues/fatiguées après le raid (simplification: on perd 50% des troupes envoyées)
        lost_troops = int(troops_sent * 0.5)
        player.troops -= lost_troops
        
        if roll <= win_chance:
            # Victoire
            rewards = {
                "gold": random.randint(100, 500),
                "iron": random.randint(10, 50),
                "components": random.randint(0, 2)
            }
            for res, amount in rewards.items():
                player.add_resource(res, amount)
            return True, f"Victoire ! Pertes: {lost_troops} troupes.", rewards
        else:
            # Défaite
            return False, f"Défaite... Pertes: {lost_troops} troupes.", {}
