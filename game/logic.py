class Unit:
    def __init__(self, level):
        self.level = level
        # Calcul du gain : niveau 1 = 1$, niveau 2 = 3$, niveau 3 = 4$... (croissance lineaire)
        if level == 1:
            self.income = 1
        else:
            self.income = level + 1 

    def get_color(self, dimension):
        # Couleur change selon le niveau et la dimension
        if dimension == 1:
            return (50, 100 + (self.level * 30) % 155, 255)
        else:
            return (255, 50, 100 + (self.level * 30) % 155)