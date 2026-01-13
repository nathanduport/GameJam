# game/main.py
import pygame
import sys
from game.config import *
from game.models.player import Player
from game.models.buildings import (
    HotelDeVille, Champ, EmptyPlot
)
from game.models.portal import Portal
from game.ui.renderer import GameRenderer

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # Initialisation du jeu
    player = Player()
    portal = Portal()
    
    # Création des bâtiments (Grille 4x2 pour demo)
    buildings = []
    
    for i in range(8): # 4x2 grid = 8 slots
        col = i % 4
        row = i // 4
        x = GRID_START_X + col * (TILE_SIZE + GRID_GAP)
        y = GRID_START_Y + row * (TILE_SIZE + GRID_GAP)
        
        if i == 0:
            buildings.append(HotelDeVille(x, y))
        elif i == 1:
            buildings.append(Champ(x, y, "food"))
        else:
            buildings.append(EmptyPlot(x, y))

    renderer = GameRenderer(screen, player, buildings, portal)

    running = True
    while running:
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            renderer.handle_events(event)

        # Game Logic Update
        for b in buildings:
            b.update(player)

        # Drawing
        renderer.draw()
        
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
