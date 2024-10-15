import pygame
from sys import exit

pygame.init() # Starts pygame and initiates all the subparts of pygame that are needed to create the game

# Display surface - the window the player will see
screen = pygame.display.set_mode((800,400)) 
pygame.display.set_caption('Maze Game') # Set the name of the maze game

clock = pygame.time.Clock()

while True: # So the display surface remains open
    # Event loop - to check for all the possible types of player input
    for event in pygame.event.get():
            if event.type == pygame.QUIT: # Allows the user to quit the game if they wish
                pygame.quit()
                exit()

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60) # While loop shouldn't run faster than argument in miliseconds