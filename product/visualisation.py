import pygame
from sys import exit

pygame.init() # Starts pygame and initiates all the subparts of pygame that are needed to create the game

# Display surface - the window the player will see
screen = pygame.display.set_mode((640,640)) 
pygame.display.set_caption('Maze Game') # Set the name of the maze game
clock = pygame.time.Clock()

small_background = pygame.image.load('Graphics/Background/Small.png')
pink = pygame.image.load('Graphics/Background/Pink.png')

while True: # So the display surface remains open
    # Event loop - to check for all the possible types of player input
    for event in pygame.event.get():
            if event.type == pygame.QUIT: # Allows the user to quit the game if they wish
                pygame.quit()
                exit()

    screen.blit(pink, (100, 100))
    screen.blit(small_background, (0,0)) # Block image transfer (put one surface on another surface)
    

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60)