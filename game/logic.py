class Unit:
    def __init__(self, level):
        self.level = level
        self.income = (2**(level-1)) 

    def get_color(self, dimension):
        if dimension == 1:
            return (50, 100 + (self.level * 30) % 155, 255)
        else:
            return (255, 50, 100 + (self.level * 30) % 155)
        