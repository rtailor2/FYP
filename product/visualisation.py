# References
## [1] Coder Space, “Python Maze Generator. Depth-First Search,” YouTube, May 05, 2022. https://www.youtube.com/watch?v=Ez7U6jU0q5k (accessed Oct. 26, 2024).
## [2] C. Code, “The Ultimate Introduction to Pygame,” www.youtube.com, Jul. 11, 2021. https://www.youtube.com/watch?v=AY9MnQ4x3zk (accessed Oct. 16, 2024).

import heapq, math, pygame, time
from random import choice, randrange
from sys import exit
from collections import deque
from queue import PriorityQueue

res = width, height = 641, 641
tile = 32
columns, rows = width // tile, height // tile

pygame.font.init()
font = pygame.font.SysFont("Arial", 50)
font_cell = pygame.font.SysFont("Arial", 15)

pygame.init() # Starts pygame and initiates all the subparts of pygame that are needed to create the game

# Display surface - the window the player will see
screen = pygame.display.set_mode((res)) 
pygame.display.set_caption('Maze Game') # Set the name of the maze game
clock = pygame.time.Clock()

# Timer variables
start_time = None # The stopwatch has not started yet
elapsed_time = 0 # To keep track of the time
end_time = None # Logs the time when the traversal is finished

small = False
medium = False
large = False
dfs = False
bfs = False
ucs = False
aStar = False

maze_generated = False
search_path = []

results = []

selected_cell = None

def select_cell(mouse_pos):
    global selected_cell, grid_cells

    x, y = mouse_pos[0] // tile, mouse_pos[1] // tile
    if 0 <= x < columns and 0 <= y < rows:
        selected_cell = grid_cells[y * columns + x]
        selected_cell.highlight()
        print("Cell selected: " + str(selected_cell.x), str(selected_cell.y))

class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False
        self.thickness = 4
        self.cost = 0 # This is the default cost of traversing to a cell

    def draw_current_cell(self):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, pygame.Color('darkorange'), (x + 2, y + 2, tile - 2, tile + 2))
    
    def draw(self):
        x, y = (self.x * tile), (self.y * tile)

        if self.walls['top']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y), (x + tile, y), self.thickness)
        if self.walls['right']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y), (x + tile, y + tile), self.thickness)
        if self.walls['bottom']:
            pygame.draw.line(screen, pygame.Color('green'), (x + tile, y + tile), (x, y + tile), self.thickness)
        if self.walls['left']:
            pygame.draw.line(screen, pygame.Color('green'), (x, y + tile), (x, y), self.thickness)

        # if ucs:
        #     for cell in grid_cells:
        #         x, y = cell.x * tile, cell.y * tile
        #         cost_display = font_cell.render(str(int(cell.cost)), True, pygame.Color('white'))
        #         screen.blit(cost_display, (x + tile // 4, y + tile // 4))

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

    def check_cell(self, x, y, grid_cells):
        find_index = lambda x, y: x + y * columns
        if (x < 0) or (x > columns - 1) or (y < 0) or (y > rows - 1):
            return False
        return grid_cells[find_index(x, y)]
    
    def check_neighbours(self, grid_cells):
        neighbours = []
        top = self.check_cell(self.x, self.y - 1, grid_cells)
        right = self.check_cell(self.x + 1, self.y, grid_cells)
        bottom = self.check_cell(self.x, self.y + 1, grid_cells)
        left = self.check_cell(self.x - 1, self.y, grid_cells)
        if top and not top.visited:
            neighbours.append(top)
        if right and not right.visited:
            neighbours.append(right)
        if bottom and not bottom.visited:
            neighbours.append(bottom)
        if left and not left.visited:
            neighbours.append(left)
        return choice(neighbours) if neighbours else False
    
    def highlight(self, color=pygame.Color('coral2')):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, color, (x + 2, y + 2, tile - 4, tile - 4))

    def set_cost(self, enemies):
        # Setting the cost of the cell based on its proximity to enemies. If a cell is closer to an enemy, it has a higher cost.
        max_distance = math.sqrt(columns ** 2 + rows ** 2) # Setting the maximum possible distance in the grid for an enemy to be
        self.cost = 0 # Default cost of a cell
        
        for enemy in enemies:
            distance = euclidean_distance(self.x, self.y, enemy.x, enemy.y)
            if distance < tile: # If the distance is not out of bounds and within the tile distance
                self.cost += (max_distance - distance) / max_distance * 100 # Normalise and scale the cost
                
    def __lt__(self, other):
        # No ordering method has been defined for the Cell class which would allow comparison of Cell objects (needed for Uniform-Cost Search).
        return self.cost < other.cost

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
    current = grid_cells[0]
    stack = []
    current.visited = True

    while True:
        neighbours = [cell for cell in [
            get_cell(grid_cells, current.x, current.y - 1), # Top
            get_cell(grid_cells, current.x + 1, current.y), # Right
            get_cell(grid_cells, current.x, current.y + 1), # Bottom
            get_cell(grid_cells, current.x - 1, current.y) # Left
        ] if cell and not cell.visited]

        if neighbours:
            next_cell = choice(neighbours)
            remove_walls(current, next_cell)
            stack.append(current)
            current = next_cell
            current.visited = True
        elif stack:
            current = stack.pop()
        else:
            break
    return grid_cells

def get_cell(grid_cells, x, y):
    if 0 <= x < columns and 0 <= y < rows:
        return grid_cells[y * columns + x]
    return None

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

grid_cells = generate_maze()
current_cell = grid_cells[0]
stack = []
paths_removed = 0
maze_complete = False

class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.player_surf = pygame.image.load('Graphics/Main Characters/Virtual Guy/Jump (32x32).png').convert_alpha()
        self.player_surf = pygame.transform.scale(self.player_surf, (30, 30))
        self.path = []
        self.last_direction = None

    def draw(self, screen):
        screen.blit(self.player_surf, (self.x * tile, self.y * tile))

    def move(self, dx, dy, grid_cells):
        # Calculation of the player's new position
        new_x, new_y = self.x + dx, self.y + dy

        # Checking if movement is within bounds
        if not ((0 <= new_x < columns) and (0 <= new_y < rows)):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]
        target_cell = grid_cells[new_y * columns + new_x]

        if dx == 1 and not current_cell.walls["right"]: # Moving right
            self.x = new_x
            self.last_direction = "right"
        elif dx == -1 and not current_cell.walls["left"]: # Moving left
            self.x = new_x
            self.last_direction = "left"
        elif dy == 1 and not current_cell.walls["bottom"]: # Moving down
            self.y = new_y
            self.last_direction = None
        elif dy == -1 and not current_cell.walls["top"]: # Moving up
            self.y = new_y
            self.last_direction = None

    def follow_path(self):
        if self.path: # Checks if there is a path
            next_cell = self.path[0] # Gets the next cell to move to
            
            self.move(next_cell.x - self.x, next_cell.y - self.y, grid_cells) # Move the player by calculating the difference in x and y
        
            if self.x == next_cell.x and self.y == next_cell.y: # Check if the player reached the next cell
                self.path.pop(0) # Remove the cell from the list as it doesn't need to be moved to anymore

player = Player(current_cell.x, current_cell.y)
        
class Enemy:
    def __init__(self, x, y, enemy_display):
        #self.x, self.y = x, y
        self.x = max(0, min(x, columns - 1))
        self.y = max(0, min(y, rows - 1))
        self.enemy_surf = pygame.image.load(enemy_display).convert_alpha()
        self.enemy_surf = pygame.transform.scale(self.enemy_surf, (30, 30))
        self.last_move_time = 0 # The time of the last move (enemies moving too quickly)
        self.move_delay = 000 # Delay in milliseconds
        self.path = [] # A path for the enemy to follow

    def draw(self, screen):
        screen.blit(self.enemy_surf, (self.x * tile, self.y * tile))

    def move(self, grid_cells):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_move_time >= self.move_delay:
            if 0 <= self.x < columns and 0 <= self.y < rows: # So the list index is not out of range
                
                # Try to follow the enemy path if there is one
                if self.path:
                    next_cell = self.path.pop(0)
                    self.x, self.y = next_cell.x, next_cell.y

            self.last_move_time = current_time

    def calculate_path(self, grid_cells, player):
        if not (0 <= self.x < columns and 0 <= self.y < rows):
            return
        start = grid_cells[self.y * columns + self.x]
        goal = grid_cells[player.y * columns + player.x]
        if bfs:
            self.path = bfs_search(grid_cells, start, goal)
        elif dfs:
            self.path = dfs_search(grid_cells, start, goal)
        elif ucs:
            self.path = ucs_search(grid_cells, start, goal)

def update_enemy_paths(enemies, grid_cells, player):
    for enemy in enemies:
        enemy.calculate_path(grid_cells, player) # The player is the target

def resolve_collisions(enemies):
    busy_cells = set() # Making a set to log enemy cells so there's no collisions
    for enemy in enemies:
        if (enemy.x, enemy.y) in busy_cells:
            enemy.path = [] # Recalculate the path of the enemy
        else:
            busy_cells.add((enemy.x, enemy.y))

def random_cell(grid_cells, count, excluded_cells):
    selected_cells = set() # Set so each cell is unique
    while len(selected_cells) < count: # Loop until number of unique cells matches the count
        cell = choice(grid_cells) # Pick a random cell
        if cell not in excluded_cells and cell not in selected_cells: # If the cell is not one enemies should avoid and is not already a cell an enemy could spawn on
            selected_cells.add(cell)
    return list(selected_cells) # Return selected cells as a list

class Button1:
    def __init__(self):
        self.button1_surf = pygame.image.load('Graphics/Levels/01.png').convert_alpha()
        self.button1_surf = pygame.transform.scale(self.button1_surf, (200, 200))

        self.rect = self.button1_surf.get_rect(topleft=(10.25, 221)) # Set the top left position
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.button1_surf, (10.25, 221))

    def check_click(self, mouse_pos):
        global small, res, width, height, tile, columns, rows, grid_cells, player, current_cell

        # Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button2.visible = False
            button3.visible = False
            small = True
            print("Small size maze selected")

            res = width, height = 321, 321
            tile = 32
            columns, rows = width // tile, height // tile

            # Display surface - the window the player will see
            screen = pygame.display.set_mode((res)) 
            #generate_maze()
            #maze_generated = True

            grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
            current_cell = grid_cells[0]
            player = Player(current_cell.x, current_cell.y)

            return True
        return False
    
class Button2:
    def __init__(self):
        self.button2_surf = pygame.image.load('Graphics/Levels/02.png').convert_alpha()
        self.button2_surf = pygame.transform.scale(self.button2_surf, (200, 200))

        self.rect = self.button2_surf.get_rect(topleft=(220.5, 221)) # Set the top left position
        self.visible = True
        
    def draw(self, screen):
        if self.visible:
            screen.blit(self.button2_surf, (220.5, 221))

    def check_click(self, mouse_pos):
        global medium, res, width, height, tile, columns, rows, grid_cells, player, current_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button3.visible = False
            medium = True
            print("Medium size maze selected")

            res = width, height = 545, 545
            tile = 32
            columns, rows = width // tile, height // tile

            # Display surface - the window the player will see
            screen = pygame.display.set_mode((res))

            grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
            current_cell = grid_cells[0]
            player = Player(current_cell.x, current_cell.y)

            return True
        return False
    
class Button3:
    def __init__(self):
        self.button3_surf = pygame.image.load('Graphics/Levels/03.png').convert_alpha()
        self.button3_surf = pygame.transform.scale(self.button3_surf, (200, 200))

        self.rect = self.button3_surf.get_rect(topleft=(430.75, 221)) # Set the top left position
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.button3_surf, (430.75, 221))

    def check_click(self, mouse_pos):
        global large, res, width, height, tile, columns, rows, grid_cells, player, current_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button2.visible = False
            large = True
            print("Small size maze selected")

            res = width, height = 865, 865
            tile = 32
            columns, rows = width // tile, height // tile

            # Display surface - the window the player will see
            screen = pygame.display.set_mode((res))

            grid_cells = [Cell(column, row) for row in range(rows) for column in range(columns)]
            current_cell = grid_cells[0]
            player = Player(current_cell.x, current_cell.y)

            return True
        return False
    
class ButtonDFS:
    def __init__(self):
        self.buttonDFS_surf = font.render(" DFS ", True, 'white')

        self.rect = self.buttonDFS_surf.get_rect(topleft=(10.25, 10.75)) # Set the top left position
        
        self.bg = (88, 169, 213)
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.buttonDFS_surf, self.rect.topleft)

    def check_click(self, mouse_pos):
        global dfs, search_path, selected_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button2.visible = False
            button3.visible = False
            buttonBFS.visible = False
            buttonUCS.visible = False
            buttonAStar.visible = False
            dfs = True
            start = grid_cells[0]
            goal = selected_cell
            search_path = dfs_search(grid_cells, start, goal)
            player.path = search_path
            if search_path:
                visualise_path(search_path)
            print("DFS selected")

            return True
        return False
    
def dfs_search(grid_cells, start, goal):
    stack = [(0, start, [start])] # Stack the paths to be explored. (Priority, current cell, path)
    visited = set() # A set to track the visited cells

    while stack:
        _, current, path = stack.pop()

        if current == goal:
            return path # If the goal is reached, return the path
        
        if current in visited:
            continue # Skip visited cells

        visited.add(current) 

        for neighbour in get_neighbours(grid_cells, current):
            if neighbour not in path and neighbour not in visited:
                stack.append((0, neighbour, path + [neighbour]))

    return [] # If no path is found, return an empty one

class ButtonBFS:
    def __init__(self):
        self.buttonBFS_surf = font.render(" BFS ", True, 'white')

        self.rect = self.buttonBFS_surf.get_rect(topleft=(10.25, 60)) # Set the top left position
        
        self.bg = (88, 169, 213)
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.buttonBFS_surf, self.rect.topleft)

    def check_click(self, mouse_pos):
        global bfs, search_path, selected_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button2.visible = False
            button3.visible = False
            buttonDFS.visible = False
            buttonUCS.visible = False
            buttonAStar.visible = False
            bfs = True
            start = grid_cells[0]
            goal = selected_cell
            search_path = bfs_search(grid_cells, start, goal)
            player.path = search_path
            if search_path:
                visualise_path(search_path)
            print("BFS selected")

            return True
        return False

def bfs_search(grid_cells, start, goal):
    queue = deque([(start, [start])])
    visited = set()

    while queue:
        current, path = queue.popleft()
        if current == goal:
            return path
        
        if current in visited:
            continue
        visited.add(current)

        for neighbour in get_neighbours(grid_cells, current):
            if neighbour not in visited:
                queue.append((neighbour, path + [neighbour]))

    return []

class ButtonUCS:
    def __init__(self):
        self.buttonUCS_surf = font.render(" UNIFORM-COST SEARCH ", True, 'white')

        self.rect = self.buttonUCS_surf.get_rect(topleft=(10.25, 110.75)) # Set the top left position
        
        self.bg = (88, 169, 213)
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.buttonUCS_surf, self.rect.topleft)

    def check_click(self, mouse_pos):
        global ucs, search_path, selected_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button2.visible = False
            button3.visible = False
            buttonBFS.visible = False
            buttonDFS.visible = False
            buttonAStar.visible = False
            ucs = True
            start = grid_cells[0]
            goal = selected_cell
            search_path = ucs_search(grid_cells, start, goal)
            player.path = search_path
            if search_path:
                visualise_path(search_path)
            print("UCS selected")

            return True
        return False
    
def ucs_search(grid_cells, start, goal):
    # Min-heap to store nodes which are sorted by cost
    open_list = []
    heapq.heappush(open_list, (0, start)) # Beginning with a cost of 0. (cost, cell)

    came_from = {} # To track the path
    cost_so_far = {start: 0} # Dictionary to store the costs of reaching each cell

    while open_list:
        # Pop the cell with the lowest cost
        current_cost, current_cell = heapq.heappop(open_list)

        if current_cell == goal:
            path = []

            while current_cell in came_from:
                path.append(current_cell)
                current_cell = came_from[current_cell]
            path.append(start)
            path.reverse()
            return path # If the goal is reached, return the path

        for neighbour in get_neighbours(grid_cells, current_cell):
            new_cost = current_cost + neighbour.cost # Adding the cost of moving to the neighbour
            
            if neighbour not in cost_so_far or new_cost < cost_so_far[neighbour]:
                cost_so_far[neighbour] = new_cost
                priority = new_cost
                heapq.heappush(open_list, (priority, neighbour))
                came_from[neighbour] = current_cell

    return [] # If no path is found, return an empty one

class ButtonAStar:
    def __init__(self):
        self.buttonAStar_surf = font.render(" A* ", True, 'white')

        self.rect = self.buttonAStar_surf.get_rect(topleft=(10.25, 160)) # Set the top left position
        
        self.bg = (88, 169, 213)
        self.visible = True
    
    def draw(self, screen):
        if self.visible:
            screen.blit(self.buttonAStar_surf, self.rect.topleft)

    def check_click(self, mouse_pos):
        global aStar, search_path, selected_cell

        #Check if the mouse position is over the button
        if self.rect.collidepoint(mouse_pos):
            self.visible = False
            button1.visible = False
            button2.visible = False
            button3.visible = False
            buttonBFS.visible = False
            buttonDFS.visible = False
            buttonUCS.visible = False
            aStar = True

            print("A* selected")
            visualise_aStar()

            return True
        return False
    
def reconstruct_path(came_from, current_state): # came_from -> dictionary mapping each state to the previous state. current_state -> goal state
    # Reconstructing the path from the start state to the current state. The state is (current_cell, visited_corners).

    path = []
    while current_state is not None:
        cell, _ = current_state
        path.append(cell)
        current_state = came_from.get(current_state)
    path.reverse()
    
    return path # Returning Cell objects representing the path from start to goal

def astar_corners_search(grid_cells, start_cell, corners, heuristic): # heurisitc -> function that estimates the remaining cost. Takes (current_cell, visited, corners).
    # A* algorithm which finds the shortest path touching all corners. Each state = tuple (current_cell, visited_corners). visited_corners is a frozenset of corner cells which have been reached.
    
    # Initilaising the start state. If the starting cell is a corner, then it will be marked as visited.
    start_visited = frozenset([start_cell]) if start_cell in corners else frozenset()
    start_state = (start_cell, start_visited)
    
    # Min-heap for open states (priority, state)
    open_list = []
    heapq.heappush(open_list, (0, start_state)) # Beginning with a cost of 0.
    
    came_from = {start_state: None} # To track the path
    cost_so_far = {start_state: 0} # Dictionary to store the costs of reaching each cell

    # If all corners have been visited, the goal is reached
    goal_visited = frozenset(corners)

    while open_list:
        # Pop the cell with the lowest cost
        current_priority, current_state = heapq.heappop(open_list)
        current_cell, visited = current_state

        # If all corners are visited, reconstruct the path
        if visited == goal_visited:
            return reconstruct_path(came_from, current_state)

        # Visit the neighbouring cells
        for neighbour in get_neighbours(grid_cells, current_cell):
            new_cost = cost_so_far[current_state] + 1 # The cost to move to a neighbour
            
            # If the neighbour is in a corner then add it to the visited set
            if neighbour in corners:
                new_visited = visited.union({neighbour})
            else:
                new_visited = visited

            next_state = (neighbour, new_visited)

            # If this is a new state OR a cheaper path to it has been found, update it
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                cost_so_far[next_state] = new_cost

                # The priority is cost_so_far + heuristic estimate of the remaining cost
                priority = new_cost + heuristic(neighbour, new_visited, corners)
                heapq.heappush(open_list, (priority, next_state))
                came_from[next_state] = current_state

    return [] # If no path was found

def heuristic_manhattan(current_cell, visited, corners): # visited -> A frozenset of corners which have already been visited
    # Calculating the greedy Manhattan heuristic between corners. This is an admissible and consistent heuristic as each move costs 1. Estimates the remaining cost as the sum of the Manhattan distances from the current cell to the nearest unvisited corner.

    # List which corners have not been visited
    unvisited = [corner for corner in corners if corner not in visited]
    if not unvisited:
        return 0
    
    total_distance = 0
    current = current_cell
    remaining = unvisited.copy()

    while remaining: # Select the closest unvisited corner, add its Manhattan distance and repeat it
        distances = [(abs(current.x - corner.x) + abs(current.y - corner.y), corner) for corner in remaining]
        d, closest = min(distances, key = lambda x: x[0])
        total_distance += d
        current = closest
        remaining.remove(closest)

    return total_distance # A number representing the estimated remaining cost

def heuristic_euclidean(current_cell, visited, corners):
   # Calculating the greedy Euclidean heuristic between corners. This is an admissible heuristic as it ever overestimates the true cost for axis-aligned moves. Estimates the remaining cost as the sum of the Euclidean distances from the current cell to the nearest unvisited corner. 

    unvisited = [corner for corner in corners if corner not in visited]
    if not unvisited:
        return 0
    
    total_distance = 0
    current = current_cell
    remaining = unvisited.copy()

    while remaining:
        distances = [(math.sqrt((current.x - corner.x)**2 + (current.y - corner.y)**2), corner) for corner in remaining]
        d, closest = min(distances, key=lambda x: x[0])
        total_distance += d
        current = closest
        remaining.remove(closest)

    return total_distance

def visualise_aStar():
    # Executes A* and visualises the path
    global grid_cells, rows, columns, player

    top_left = grid_cells[0]
    top_right = grid_cells[columns-1]
    bottom_left = grid_cells[columns * (rows-1)]
    bottom_right = grid_cells[columns * rows-1]
    
    corners = [top_left, top_right, bottom_left, bottom_right, top_left]

    start = top_left

    path = astar_corners_search(grid_cells, start, corners, heuristic_manhattan)

    player.path = path

    if path:
        visualise_path(path)
    else:
        print("No path found!")

def get_neighbours(grid_cells, cell):
    neighbours = []

    if not cell.walls["top"]:
        top = get_cell(grid_cells, cell.x, cell.y - 1)
        if top:
            neighbours.append(top)
    if not cell.walls["right"]:
        right = get_cell(grid_cells, cell.x + 1, cell.y)
        if right:
            neighbours.append(right)
    if not cell.walls["bottom"]:
        bottom = get_cell(grid_cells, cell.x, cell.y + 1)
        if bottom:
            neighbours.append(bottom)
    if not cell.walls["left"]:
        left = get_cell(grid_cells, cell.x - 1, cell.y)
        if left:
            neighbours.append(left)
            
    return neighbours

def visualise_path(path):
    if not path:
        print("No path.")
        return
    
    global player
    player.path = path

    # draw_grid(grid_cells, player, [enemy1, enemy2, enemy3])

    for step in path:
        # player.follow_path()
        step.highlight(pygame.Color("coral3"))
        draw_grid(grid_cells, player, [enemy1, enemy2, enemy3])

def draw_grid(grid_cells, player, enemies):
    for cell in grid_cells:
        cell.draw()

    for step in player.path:
        step.highlight(pygame.Color("coral3"))

    player.draw(screen)
    pygame.display.update()

def euclidean_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

def draw_timer(screen, elapsed_time):
    timer_text = font.render(f"Time: {elapsed_time:.5f}s", True, pygame.Color('white'))
    screen.blit(timer_text, (10, 10)) # Draw the timer in the top-left corner

button1 = Button1()
button2 = Button2()
button3 = Button3()
buttonDFS = ButtonDFS()
buttonBFS = ButtonBFS()
buttonUCS = ButtonUCS()
buttonAStar = ButtonAStar()

cell = choice(grid_cells)

excluded_cells = {grid_cells[0]} # {} creates a set with the selected cell
enemy_cells = random_cell(grid_cells, 3, excluded_cells) 

enemy1 = Enemy(enemy_cells[0].x, enemy_cells[0].y, 'Graphics/Enemies/Enemy 1/Idle (36x30).png')
enemy2 = Enemy(enemy_cells[1].x, enemy_cells[1].y, 'Graphics/Enemies/Enemy 2/Idle-Run (44x30).png')
enemy3 = Enemy(enemy_cells[2].x, enemy_cells[2].y, 'Graphics/Enemies/Enemy 3/Idle (40x48).png')

corners = [
    grid_cells[columns-1], # Top right
    grid_cells[columns * (rows-1) + (columns-1)], # Bottom right
    grid_cells[columns * (rows-1)], # Bottom left
    grid_cells[0] # Returning to the top left
]

while True: # So the display surface remains open

    screen.fill(pygame.Color('darkslategray'))

    button1.draw(screen)
    button2.draw(screen)
    button3.draw(screen)
    buttonDFS.draw(screen)
    buttonBFS.draw(screen)
    buttonUCS.draw(screen)
    buttonAStar.draw(screen)
    draw_timer(screen, elapsed_time)

    enemies = [enemy1, enemy2, enemy3]

    if start_time is not None: # If the timer has started
        elapsed_time = time.time() - start_time # Update the timer

    if small == True:
        limit = 3
    if medium == True:
        limit = 15
    if large == True:
        limit = 30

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

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: # If the left mouse button is clicked
                mouse_pos = pygame.mouse.get_pos()
                select_cell(mouse_pos)
                mouse_pos = event.pos
                col = mouse_pos[0] // tile # Calculating the column based on x-position of mouse
                row = mouse_pos[1] // tile # Calculating the row based on y-position

                if 0 <= col < columns and 0 <= row < rows: # Click must be within the grid
                    selected_cell = grid_cells[row * columns + col]
                    selected_cell.visited = True # Setting the cell as visited

                if buttonDFS.visible and buttonBFS.visible and buttonUCS.visible and buttonAStar.visible:
                    button1.check_click(mouse_pos)
                    button2.check_click(mouse_pos)
                    button3.check_click(mouse_pos)
                    buttonDFS.check_click(mouse_pos)
                    buttonBFS.check_click(mouse_pos)
                    buttonUCS.check_click(mouse_pos)
                    buttonAStar.check_click(mouse_pos)
                selected_cell.highlight()

    if button1.visible == False and buttonDFS.visible == False and buttonBFS.visible == False and buttonUCS.visible == False and buttonAStar.visible == False: # Check if the button was clicked
        [cell.draw() for cell in grid_cells]
        current_cell.visited = True
        current_cell.draw_current_cell()

        next_cell = current_cell.check_neighbours(grid_cells)
        if next_cell:
            next_cell.visited = True
            stack.append(current_cell)
            remove_walls(current_cell, next_cell)
            current_cell = next_cell
        elif stack:
            current_cell = stack.pop()

        if (paths_removed < limit):
            add_extra_paths(grid_cells)
            paths_removed += 1

        if current_cell == grid_cells[0]:
            if dfs or bfs or ucs or aStar:
                if player.path:
                    player.follow_path() # Update the player position

                    for enemy in enemies:
                        enemy.move(grid_cells) # Update the enemy positions

                    update_enemy_paths(enemies, grid_cells, player) # Update enemy paths if needed
                    resolve_collisions(enemies) # Resolve collisions if needed
                                    
                else:
                    start_time = time.time() # Start the timer
                    if dfs:
                        search_path = dfs_search(grid_cells, grid_cells[0], selected_cell)
                        algo_time = time.time() - start_time
                        results.append([["DFS", len(search_path), f"{algo_time:.5f}s"]])
                        visualise_path(search_path)
                    elif bfs:
                        search_path = bfs_search(grid_cells, grid_cells[0], selected_cell)
                        algo_time = time.time() - start_time
                        results.append([["BFS", len(search_path), f"{algo_time:.5f}s"]])
                        visualise_path(search_path)
                    elif ucs:
                        search_path = ucs_search(grid_cells, grid_cells[0], selected_cell)
                        algo_time = time.time() - start_time
                        results.append([["UCS", len(search_path), f"{algo_time:.5f}s"]])
                        visualise_path(search_path)
                    elif aStar:
                        search_path = astar_corners_search(grid_cells, grid_cells[0], corners, heuristic_manhattan)
                        algo_time = time.time() - start_time
                        results.append([["A*", len(search_path), f"{algo_time:.5f}s"]])
                        visualise_aStar()
                    print(results[0])

            pygame.draw.rect(screen, pygame.Color('darkslategray'), (current_cell.x + 2, current_cell.y + 2, tile - 2, tile + 2))
            
            for enemy in [enemy1, enemy2, enemy3]:
                enemy.draw(screen)
                enemy.move(grid_cells)

            player.draw(screen) # Drawing the player

            for cell in grid_cells:
                cell.set_cost(enemies)

            start_cell = grid_cells[player.y * columns + player.x]
        
            draw_grid(grid_cells, player, [enemy1, enemy2, enemy3])

        if selected_cell.highlight():
            pygame.draw.rect(screen, pygame.Color('coral2'), (selected_cell.x + 2, selected_cell.y + 2, tile - 4, tile + 4))

    pygame.display.update() # Updates the display surface so anything drawn inside the loop is displayed to the player
    clock.tick(60)