# References
## [1] Coder Space, “Python Maze Generator. Depth-First Search,” YouTube, May 05, 2022. https://www.youtube.com/watch?v=Ez7U6jU0q5k (accessed Oct. 26, 2024).
## [2] C. Code, “The Ultimate Introduction to Pygame,” www.youtube.com, Jul. 11, 2021. https://www.youtube.com/watch?v=AY9MnQ4x3zk (accessed Oct. 16, 2024).

import pygame
from random import choice, randrange
from sys import exit

res = width, height = 641, 641
tile = 32
columns, rows = width // tile, height // tile
pygame.init() # Starts pygame and initiates all the subparts of pygame that are needed to create the game

# Display surface - the window the player will see
screen = pygame.display.set_mode((res)) 
pygame.display.set_caption('Maze Game') # Set the name of the maze game
clock = pygame.time.Clock()

#small_background = pygame.image.load('product/Graphics/Background/Small.png').convert_alpha()

class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False
        self.thickness = 4
        self.colors = []
        self.color = 50

    def draw_current_cell(self):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, pygame.Color('darkorange'), (x + 2, y + 2, tile - 2, tile + 2))
    
    def draw(self):
        x, y = (self.x * tile), (self.y * tile)

        #if self.visited:
        #    pygame.draw.rect(screen, pygame.Color('black'), (x, y, tile, tile))

        if self.walls['top']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y), (x + tile, y), self.thickness)
        if self.walls['right']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y), (x + tile, y + tile), self.thickness)
        if self.walls['bottom']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y + tile), (x, y + tile), self.thickness)
        if self.walls['left']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y + tile), (x, y), self.thickness)

    def get_rects(self):
        rects = []
        x, y = (self.x * tile), (self.y * tile)
        if self.walls['top']:
            rects.append(pygame.Rect((x, y), (tile, self.thickness)))
        if self.walls['right']:
            rects.append(pygame.Rect((x + tile, y), (self.thickness, tile)))
        if self.walls['bottom']:
            rects.append(pygame.Rect((x, y + tile), (tile, self.thickness)))
        if self.walls['left']:
            rects.append(pygame.Rect((x, y), (self.thickness), tile))
        return rects

    def check_cell(self, x, y):
        find_index = lambda x, y: x + y * columns
        if (x < 0) or (x > columns - 1) or (y < 0) or (y > rows - 1):
            return False
        return grid_cells[find_index(x, y)]
    
    def check_neighbours(self):
        neighbours = []
        top = self.check_cell(self.x, self.y - 1)
        right = self.check_cell(self.x + 1, self.y)
        bottom = self.check_cell(self.x, self.y + 1)
        left = self.check_cell(self.x - 1, self.y)
        if top and not top.visited:
            neighbours.append(top)
        if right and not right.visited:
            neighbours.append(right)
        if bottom and not bottom.visited:
            neighbours.append(bottom)
        if left and not left.visited:
            neighbours.append(left)
        return choice(neighbours) if neighbours else False
    
def remove_walls(current, next):
    dx = current.x - next.x
    if dx == 1:
        current.walls['left'] = False
        next.walls['right'] = False
    elif dx == -1:
        current.walls['right'] = False
        next.walls['left'] = False

    dy = current.y - next.y
    if dy == 1:
        current.walls['top'] = False
        next.walls['bottom'] = False
    elif dy == -1:
        current.walls['bottom'] = False
        next.walls['top'] = False

def generate_maze():
    grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
    current_cell = grid_cells[0]
    array = []
    break_count = 1

    while break_count != len(grid_cells):
        current_cell.visited = True
        next_cell = current_cell.check_neighbours(grid_cells)
        if next_cell:
            next_cell.visited = True
            break_count += 1
            array.append(current_cell)
            remove_walls(current_cell, next_cell)
            current_cell = next_cell
        elif array:
            current_cell = array.pop()
    return grid_cells

def add_extra_paths(grid_cells, extra_paths=10):
    for x in range(extra_paths):

        # Pick a random cell
        cell = choice(grid_cells)

        # Find the neighbours of the cell
        neighbours = []
        if cell.y > 0:
            neighbours.append(grid_cells[(cell.x) + (cell.y - 1) * columns]) # Top
        if cell.x < columns - 1:
            neighbours.append(grid_cells[(cell.x + 1) + cell.y * columns]) # Right
        if cell.y < rows - 1:
            neighbours.append(grid_cells[(cell.x) + (cell.y + 1) * columns]) # Bottom
        if cell.x > 0:
            neighbours.append(grid_cells[(cell.x - 1) + cell.y * columns]) # Left

        # Randomly select a neighbouring cell and remove the walls if they're still up
        if neighbours:
            neighbour = choice(neighbours)
            if cell.x == neighbour.x:
                if cell.y < neighbour.y: # If the neighbour is below
                    cell.walls["bottom"] = False
                    neighbour.walls["top"] = False
                elif cell.y > neighbour.y: # If the neighbour is above
                    cell.walls["top"] = False
                    neighbour.walls["bottom"] = False
            elif cell.y == neighbour.y:
                if cell.x < neighbour.x: # If the neighbour is to the right
                    cell.walls["right"] = False
                    neighbour.walls["left"] = False
                elif cell.x > neighbour.x: # If the neighbour is to the left
                    cell.walls["left"] = False
                    neighbour.walls["right"] = False


grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
current_cell = grid_cells[0]
stack = []
paths_removed = 0
maze_complete = False

class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.player_surf = pygame.image.load('Graphics/Main Characters/Virtual Guy/Jump (32x32).png').convert_alpha()
        self.player_surf = pygame.transform.scale(self.player_surf, (32, 32))

    def draw(self, screen):
        screen.blit(self.player_surf, (self.x * tile, self.y * tile))
        #px, py = ((self.x * tile + tile // 2), (self.y * tile + tile // 2))
        #player_rect = player_surf.get_rect(midleft = (80, 200))

    def move(self, dx, dy, grid_cells):
        # Calculation of the players new position
        new_x, new_y = self.x + dx, self.y + dy

        # Checking if movement is within bounds
        if not ((0 <= new_x < columns) and (0 <= new_y < rows)):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]
        target_cell = grid_cells[new_y * columns + new_x]

        if dx == 1 and not current_cell.walls["right"]: # Moving right
            self.x = new_x
        elif dx == -1 and not current_cell.walls["left"]: # Moving left
            self.x = new_x
        elif dy == 1 and not current_cell.walls["bottom"]: # Moving down
            self.y = new_y
        elif dy == -1 and not current_cell.walls["top"]: # Moving up
            self.y = new_y
        
player = Player(current_cell.x, current_cell.y)
        
class Enemy1:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.enemy1_surf = pygame.image.load('Graphics/Enemies/Enemy 1/Idle (36x30).png').convert_alpha()
        self.enemy1_surf = pygame.transform.scale(self.enemy1_surf, (32, 32))

    def draw(self, screen):
        screen.blit(self.enemy1_surf, (self.x * tile, self.y * tile))
        #px, py = ((self.x * tile + tile // 2), (self.y * tile + tile // 2))
        #player_rect = player_surf.get_rect(midleft = (80, 200))

    def move(self, dx, dy, grid_cells):
        # Calculation of the enemy 1's new position
        new_x, new_y = self.x + dx, self.y + dy

        # Checking if movement is within bounds
        if not ((0 <= new_x < columns) and (0 <= new_y < rows)):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]
        target_cell = grid_cells[new_y * columns + new_x]

cell = choice(grid_cells)
enemy1 = Enemy1(cell.x, cell.y)

class Enemy2:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.enemy2_surf = pygame.image.load('Graphics/Enemies/Enemy 2/Idle-Run (44x30).png').convert_alpha()
        self.enemy2_surf = pygame.transform.scale(self.enemy2_surf, (32, 32))

    def draw(self, screen):
        screen.blit(self.enemy2_surf, (self.x * tile, self.y * tile))
        #px, py = ((self.x * tile + tile // 2), (self.y * tile + tile // 2))
        #player_rect = player_surf.get_rect(midleft = (80, 200))

    def move(self, dx, dy, grid_cells):
        # Calculation of the enemy 1's new position
        new_x, new_y = self.x + dx, self.y + dy

        # Checking if movement is within bounds
        if not ((0 <= new_x < columns) and (0 <= new_y < rows)):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]
        target_cell = grid_cells[new_y * columns + new_x]

cell = choice(grid_cells)
enemy2 = Enemy2(cell.x, cell.y)

class Enemy3:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.enemy3_surf = pygame.image.load('Graphics/Enemies/Enemy 3/Idle (40x48).png').convert_alpha()
        self.enemy3_surf = pygame.transform.scale(self.enemy3_surf, (32, 32))

    def draw(self, screen):
        screen.blit(self.enemy3_surf, (self.x * tile, self.y * tile))
        #px, py = ((self.x * tile + tile // 2), (self.y * tile + tile // 2))
        #player_rect = player_surf.get_rect(midleft = (80, 200))

    def move(self, dx, dy, grid_cells):
        # Calculation of the enemy 1's new position
        new_x, new_y = self.x + dx, self.y + dy

        # Checking if movement is within bounds
        if not ((0 <= new_x < columns) and (0 <= new_y < rows)):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]
        target_cell = grid_cells[new_y * columns + new_x]

cell = choice(grid_cells)
enemy3 = Enemy3(cell.x, cell.y)

while True: # So the display surface remains open

    screen.fill(pygame.Color('darkslategray'))

    # Event loop - to check for all the possible types of player input
    for event in pygame.event.get():
            if event.type == pygame.QUIT: # Allows the user to quit the game if they wish
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    player.move(1, 0, grid_cells)
                elif event.key == pygame.K_LEFT:
                    player.move(-1, 0, grid_cells)
                elif event.key == pygame.K_DOWN:
                    player.move(0, 1, grid_cells)
                elif event.key == pygame.K_UP:
                    player.move(0, -1, grid_cells)

    [cell.draw() for cell in grid_cells]

    current_cell.visited = True
    current_cell.draw_current_cell()
    
    #[pygame.draw.rect(screen, colors[i], (cell.x * tile + 5, cell.y * tile + 5, tile - 10, tile - 10), border_radius = 12) for i, cell in enumerate(stack)]
    #screen.blit(small_background, (0,0)) # Block image transfer (put one surface on another surface)
    #screen.blit(Player.player_surf, Player.player_rect)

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

    if (paths_removed < 15):
        add_extra_paths(grid_cells)
        paths_removed += 1

    if current_cell == grid_cells[0]:
        pygame.draw.rect(screen, pygame.Color('darkslategray'), (current_cell.x + 2, current_cell.y + 2, tile - 2, tile + 2))
        player.draw(screen) # Drawing the player
        enemy1.draw(screen)
        enemy2.draw(screen)
        enemy3.draw(screen)

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60)