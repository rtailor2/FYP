import pygame
from random import choice
from sys import exit

res = width, height = 641, 641
tile = 32
columns, rows = width // tile, height // tile
pygame.init() # Starts pygame and initiates all the subparts of pygame that are needed to create the game

# Display surface - the window the player will see
screen = pygame.display.set_mode((res)) 
pygame.display.set_caption('Maze Game') # Set the name of the maze game
clock = pygame.time.Clock()

small_background = pygame.image.load('product/Graphics/Background/Small.png').convert_alpha()

player_surf = pygame.image.load('product/Graphics/Main Characters/Virtual Guy/Idle (32x32).png').convert_alpha()
player_rect = player_surf.get_rect(midleft = (80, 200))

class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False
    
    def draw(self):
        x, y = self.x * tile, self.y * tile
        if self.visited:
            pygame.draw.rect(screen, pygame.Color('black'), (x, y, tile, tile))

        if self.walls['top']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y), (x + tile, y), 2)
        if self.walls['right']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y), (x + tile, y + tile), 2)
        if self.walls['bottom']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y + tile), (x, y + tile), 2)
        if self.walls['left']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y + tile), (x, y), 2)

grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
current_cell = grid_cells[0]
stack = []


while True: # So the display surface remains open
    # Event loop - to check for all the possible types of player input
    for event in pygame.event.get():
            if event.type == pygame.QUIT: # Allows the user to quit the game if they wish
                pygame.quit()
                exit()

    [cell.draw() for cell in grid_cells]

    #screen.blit(small_background, (0,0)) # Block image transfer (put one surface on another surface)
    #screen.blit(player_surf, player_rect)

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60)