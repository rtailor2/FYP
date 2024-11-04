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

    [cell.draw() for cell in grid_cells]
    current_cell.visited = True
    current_cell.draw_current_cell()
    
    #[pygame.draw.rect(screen, colors[i], (cell.x * tile + 5, cell.y * tile + 5, tile - 10, tile - 10), border_radius = 12) for i, cell in enumerate(stack)]
    #screen.blit(small_background, (0,0)) # Block image transfer (put one surface on another surface)
    #screen.blit(player_surf, player_rect)

    next_cell = current_cell.check_neighbours()
    if next_cell:
        next_cell.visited = True
        stack.append(current_cell)
        #colors.append((min(color, 255), 10, 100))
        #color += 1
        remove_walls(current_cell, next_cell)
        current_cell = next_cell
    elif stack:
            current_cell = stack.pop()

    paths_removed += 1
    if (paths_removed < 10):
        add_extra_paths(grid_cells)

    if current_cell == grid_cells[0]:
        pygame.draw.rect(screen, pygame.Color('darkslategray'), (current_cell.x + 2, current_cell.y + 2, tile - 2, tile + 2))

    player = Player()

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60)