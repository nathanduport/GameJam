# game/config.py

# Configuration de l'écran
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "City Builder & Portal Raider"

# Couleurs (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 50, 200)
YELLOW = (200, 200, 50)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
BROWN = (139, 69, 19)
CYAN = (0, 255, 255)

# Ressources initiales
INITIAL_RESOURCES = {
    "gold": 500,
    "wood": 100,
    "iron": 50,
    "food": 100,
    "components": 0
}

# Coûts de base (exemple)
BASE_BUILDING_COST = {
    "wood": 50,
    "gold": 100
}

# Dimensions de la grille (simplifiée pour le prototype)
GRID_WIDTH = 5
GRID_HEIGHT = 4
TILE_SIZE = 100
GRID_GAP = 20
GRID_START_X = 50
GRID_START_Y = 100
