# References
## [1] Coder Space, “Python Maze Generator. Depth-First Search,” YouTube, May 05, 2022. https://www.youtube.com/watch?v=Ez7U6jU0q5k (accessed Oct. 26, 2024).
## [2] C. Code, “The Ultimate Introduction to Pygame,” www.youtube.com, Jul. 11, 2021. https://www.youtube.com/watch?v=AY9MnQ4x3zk (accessed Oct. 16, 2024).

import heapq
import math
import random
import pygame
import time
import json
import os
from random import choice
from sys import exit
from collections import deque

# Pygame visualisation
tile = 32

pygame.init()
pygame.font.init()

# def visualise_maze(maze, columns, rows, tile, path=None):
#     pygame.init()

#     screen = pygame.display.set_mode(columns * tile, rows * tile)

#     pygame.display.set_caption('Maze Game')

#     clock = pygame.time.Clock()

#     pygame.font.init()

#     font = pygame.font.SysFont("Arial", 50)

#     start_time = time.time()

#     running = True

#     while running:
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 running = False

#         screen.fill(pygame.Color("black"))

#         for cell in maze:
#             cell.draw(screen)

#         # Highlight the solution path if there is one
#         if path:
#             for cell in path:
#                 pygame.draw.rect(screen, pygame.Color("coral"), (cell.x * tile + 2, cell.y * tile + 2, tile - 4, tile - 4))

#         # Displaying the timer
#         elapsed_time = time.time() - start_time
#         timer_text = font.render(f"Time: {elapsed_time:.2f}s", True, pygame.Color("white"))
#         screen.blit(timer_text, (10, 10))

#         pygame.display.update()
#         clock.tick(60)

#         if elapsed_time > 5:
#             running = False

#     pygame.quit()

""" def select_cell(mouse_pos):
    global selected_cell, grid_cells

    x, y = mouse_pos[0] // tile, mouse_pos[1] // tile
    if 0 <= x < columns and 0 <= y < rows:
        selected_cell = grid_cells[y * columns + x]
        selected_cell.highlight()
        print("Cell selected: " + str(selected_cell.x), str(selected_cell.y)) """

# Maze cell and maze generation
class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False
        self.thickness = 4
        self.cost = 0 # This is the default cost of traversing to a cell

    # So it can be used in sets/dictionaries
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def to_dict(self):
        return {"x": self.x, "y": self.y, "walls": self.walls}
    
    def draw_current_cell(self):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, pygame.Color('darkorange'), (x + 2, y + 2, tile - 2, tile + 2))
    
    # Drawing cell walls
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
    
    def check_neighbours(self, grid_cells, columns, rows):
        neighbours = []
        top = get_cell(grid_cells, self.x, self.y - 1, columns, rows)
        right = get_cell(grid_cells, self.x + 1, self.y, columns, rows)
        bottom = get_cell(grid_cells, self.x, self.y + 1, columns, rows)
        left = get_cell(grid_cells, self.x - 1, self.y, columns, rows)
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

# Getting a cell's coordinates
def get_cell(grid_cells, x, y, columns, rows):
    if 0 <= x < columns and 0 <= y < rows:
        return grid_cells[y * columns + x]
    return None

def visual_generate_maze(columns, rows, tile, screen, clock):
    grid = [Cell(x, y) for y in range(rows) for x in range(columns)]

    current = grid[0]
    current.visited = True
    stack = [current]

    while stack:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
        
        # Looking for neighbours that have not been visited yet
        neighbours = []

        x, y = current.x, current.y

        if y > 0:
            top = get_cell(grid, x, y - 1, columns, rows)
            if not top.visited:
                neighbours.append(top)
            
        if x < columns - 1:
            right = get_cell(grid, x + 1, y, columns, rows)
            if not right.visited:
                neighbours.append(right)

        if y < rows - 1:
            bottom = get_cell(grid, x, y + 1, columns, rows)
            if not bottom.visited:
                neighbours.append(bottom)

        if x > 0:
            left = get_cell(grid, x - 1, y, columns, rows)
            if not left.visited:
                neighbours.append(left)

        if neighbours:
            next_cell = choice(neighbours)
            remove_walls(current, next_cell)
            next_cell.visited = True
            stack.append(current)
            current = next_cell
        else:
            current = stack.pop()

        # Updating the display
        screen.fill(pygame.Color("darkslategray"))

        for cell in grid:
            cell.draw()

        # Highlighting the current cell
        current.highlight(pygame.Color("darkorange"))

        pygame.display.update()

        clock.tick(60)

    return grid

def add_extra_paths(grid, columns, rows, extra_paths=10):
    # Randomly removing walls to create extra paths
    for _ in range(extra_paths):

        # Pick a random cell
        cell = random.choice(grid)

        # Find the neighbours of the cell
        neighbours = []
        x, y = cell.x, cell.y
        if y > 0:
            neighbours.append(get_cell(grid, x, y - 1, columns, rows)) # Top
        if x < columns - 1:
            neighbours.append(get_cell(grid, x + 1, y, columns, rows)) # Right
        if y < rows - 1:
            neighbours.append(get_cell(grid, x, y + 1, columns, rows)) # Bottom
        if x > 0:
            neighbours.append(get_cell(grid, x - 1, y, columns, rows)) # Left

        # Randomly select a neighbouring cell and remove the walls if they're still up
        if neighbours:
            neighbour = random.choice(neighbours)

            if cell.x == neighbour.x:
                if cell.y < neighbour.y: # If the neighbour is below
                    cell.walls["bottom"] = False
                    neighbour.walls["top"] = False
                else: # If the neighbour is above
                    cell.walls["top"] = False
                    neighbour.walls["bottom"] = False

            elif cell.y == neighbour.y:
                if cell.x < neighbour.x: # If the neighbour is to the right
                    cell.walls["right"] = False
                    neighbour.walls["left"] = False
                else: # If the neighbour is to the left
                    cell.walls["left"] = False
                    neighbour.walls["right"] = False

# grid_cells = generate_maze(columns, rows)
# current_cell = grid_cells[0]
# stack = []
# paths_removed = 0
# maze_complete = False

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

#player = Player(current_cell.x, current_cell.y)
        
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

# Search algorithms

def get_neighbours(grid, cell, columns, rows):
    neighbours = []

    x, y = cell.x, cell.y

    if not cell.walls["top"] and y > 0:
        neighbours.append(grid[(y - 1) * columns + x])
    if not cell.walls["right"] and x < columns - 1:
        neighbours.append(grid[y  * columns + (x + 1)])
    if not cell.walls["bottom"] and y < rows - 1:
        neighbours.append(grid[(y + 1) * columns + x])
    if not cell.walls["left"] and x > 0:
        neighbours.append(grid[y * columns + (x - 1)])
            
    return neighbours
    
def dfs_search(grid, start, goal, columns, rows):
    stack = [(start, [start])] # Stack the paths to be explored. (Priority, current cell, path)
    visited = set() # A set to track the visited cells

    while stack:
        current, path = stack.pop()

        if current == goal:
            return path # If the goal is reached, return the path
        
        if current in visited:
            continue # Skip visited cells

        visited.add(current) 

        for neighbour in get_neighbours(grid, current, columns, rows):
            if neighbour not in path and neighbour not in visited:
                stack.append((neighbour, path + [neighbour]))

    return [] # If no path is found, return an empty one

def bfs_search(grid, start, goal, columns, rows):

    queue = deque([(start, [start])])
    visited = set()

    while queue:
        current, path = queue.popleft()
        if current == goal:
            return path
        
        if current in visited:
            continue

        visited.add(current)

        for neighbour in get_neighbours(grid, current, columns, rows):
            if neighbour not in visited:
                queue.append((neighbour, path + [neighbour]))

    return []
    
def ucs_search(grid, start, goal, columns, rows):
    # Min-heap to store nodes which are sorted by cost
    heap = [(0, start, [start])]

    visited = {}

    while heap:

        cost, current, path = heapq.heappop(heap)

        if current == goal:
            return path
        if current in visited and visited[current] <= cost:
            continue

        visited[current] = cost

        for neighbour in get_neighbours(grid, current, columns, rows):
            heapq.heappush(heap, (cost + 1, neighbour, path + [neighbour]))

    return []
    
# A* four corners

def astar_corners_search(grid, start, corners, heuristic, columns, rows): # Each state = tuple (current_cell, frozenset of visited_corners)
    
    # Initilaising the start state. If the starting cell is a corner, then it will be marked as visited.
    start_visited = frozenset([start]) if start in corners else frozenset()
    start_state = (start, start_visited)
    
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
        for neighbour in get_neighbours(grid, current_cell, columns, rows):
            new_cost = cost_so_far[current_state] + 1 # The cost to move to a neighbour
            
            new_visited = visited

            if neighbour in corners:
                new_visited = visited.union({neighbour})

            next_state = (neighbour, new_visited)

            # If this is a new state OR a cheaper path to it has been found, update it
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                cost_so_far[next_state] = new_cost

                # The priority is cost_so_far + heuristic estimate of the remaining cost
                priority = new_cost + heuristic(neighbour, new_visited, corners)
                heapq.heappush(open_list, (priority, next_state))
                came_from[next_state] = current_state

    return [] # If no path was found

def reconstruct_path(came_from, current_state): # came_from -> dictionary mapping each state to the previous state. current_state -> goal state
    # Reconstructing the path from the start state to the current state. The state is (current_cell, visited_corners).

    path = []
    while current_state is not None:
        cell, _ = current_state
        path.append(cell)
        current_state = came_from.get(current_state)
    path.reverse()
    
    return path # Returning Cell objects representing the path from start to goal

def heuristic_manhattan(cell, visited, corners): # visited -> A frozenset of corners which have already been visited
    # Calculating the greedy Manhattan heuristic between corners. This is an admissible and consistent heuristic as each move costs 1. Estimates the remaining cost as the sum of the Manhattan distances from the current cell to the nearest unvisited corner.

    # List which corners have not been visited
    unvisited = [corner for corner in corners if corner not in visited]
    if not unvisited:
        return 0
    
    total_distance = 0
    current = cell
    remaining = unvisited.copy()

    while remaining: # Select the closest unvisited corner, add its Manhattan distance and repeat it
        distances = [(abs(current.x - corner.x) + abs(current.y - corner.y), corner) for corner in remaining]
        d, closest = min(distances, key = lambda x: x[0])
        total_distance += d
        current = closest
        remaining.remove(closest)

    return total_distance # A number representing the estimated remaining cost

def heuristic_euclidean(cell, visited, corners):
   # Calculating the greedy Euclidean heuristic between corners. This is an admissible heuristic as it ever overestimates the true cost for axis-aligned moves. Estimates the remaining cost as the sum of the Euclidean distances from the current cell to the nearest unvisited corner. 

    unvisited = [corner for corner in corners if corner not in visited]
    if not unvisited:
        return 0
    
    total_distance = 0
    current = cell
    remaining = unvisited.copy()

    while remaining:
        distances = [(math.sqrt((current.x - corner.x)**2 + (current.y - corner.y)**2), corner) for corner in remaining]
        d, closest = min(distances, key=lambda x: x[0])
        total_distance += d
        current = closest
        remaining.remove(closest)

    return total_distance

# Highlighting the cells if a search path has been found
def animate_path(path, maze, tile, screen, clock):
    for cell in path:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        screen.fill(pygame.Color("darkslategray"))

        for c in maze:
            c.draw()

        cell.highlight(pygame.Color("coral"))
        
        pygame.display.update()

        clock.tick(100000)

    pygame.time.delay(500) # Pausing after each path is found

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


#cell = choice(grid_cells)

# excluded_cells = {grid_cells[0]} # {} creates a set with the selected cell
# enemy_cells = random_cell(grid_cells, 3, excluded_cells) 

# enemy1 = Enemy(enemy_cells[0].x, enemy_cells[0].y, 'Graphics/Enemies/Enemy 1/Idle (36x30).png')
# enemy2 = Enemy(enemy_cells[1].x, enemy_cells[1].y, 'Graphics/Enemies/Enemy 2/Idle-Run (44x30).png')
# enemy3 = Enemy(enemy_cells[2].x, enemy_cells[2].y, 'Graphics/Enemies/Enemy 3/Idle (40x48).png')

# corners = [
#     grid_cells[columns-1], # Top right
#     grid_cells[columns * (rows-1) + (columns-1)], # Bottom right
#     grid_cells[columns * (rows-1)], # Bottom left
#     grid_cells[0] # Returning to the top left
# ]

# Running experiments
def run_experiments():
    # Setting maze parameters based on the size
    maze_sizes = {"small": (321, 321),
                  "medium": (545, 545),
                  "large": (865, 865)
    }

    overall_results = {}
    experiments_folder = "experiments"
    os.makedirs(experiments_folder, exist_ok=True)

    algorithms = {
        "DFS": dfs_search,
        "BFS": bfs_search,
        "UCS": ucs_search,
        "A*_Manhattan": lambda grid, start, goal, cols, rows, corners: astar_corners_search(grid, start, corners, heuristic_manhattan, cols, rows),
        "A*_Euclidean": lambda grid, start, goal, cols, rows, corners: astar_corners_search(grid, start, corners, heuristic_euclidean, cols, rows)
    }
    
    global screen, clock 

    for size, (maze_width, maze_height) in maze_sizes.items():
        cols = maze_width // tile
        rows = maze_height // tile

        print(f"Generating {size} maze ({cols} columns x {rows} rows.)")

        # Setting the display for the current maze size
        screen = pygame.display.set_mode((cols * tile, rows * tile))

        pygame.display.set_caption(f"Maze Generation: {size}")

        clock = pygame.time.Clock()

        # Generating the maze for each maze size but only once
        maze = visual_generate_maze(cols, rows, tile, screen, clock)

        add_extra_paths(maze, cols, rows, extra_paths=10)

        # Saving maze information to a JSON file
        maze_info = [cell.to_dict() for cell in maze]

        maze_folder = os.path.join(experiments_folder, size)

        os.makedirs(maze_folder, exist_ok=True)

        maze_filename = os.path.join(maze_folder, f"{size}_maze.json")
        
        with open (maze_filename, "w") as f:
            json.dump(maze_info, f, indent=2)

        print(f"Saved {size} maze to {maze_filename}.")

        overall_results[size] = {}

        # Defining the start and goal cells for non-A*
        start_cell = maze[0]
        goal_cell = maze[-1]

        # Defining the four corners for A*
        top_left = maze[0]
        top_right = maze[cols - 1]
        bottom_left = maze[(rows - 1) * cols]
        bottom_right = maze[-1]
        corners = [top_left, top_right, bottom_left, bottom_right]

        for algo_name, algo_func in algorithms.items():
            print(f"Running {algo_name} experiments for {size} maze.")

            algo_results = []

            for run in range(1, 101):
                run_start = time.time()

                if algo_name.startswith("A*_"):
                    path = algo_func(maze, top_left, goal_cell, cols, rows, corners)
                else:
                    path = algo_func(maze, start_cell, goal_cell, cols, rows)

                run_elapsed = time.time() - run_start

                path_length = len(path) if path else None

                experiment_data = {
                    "run": run,
                    "time": run_elapsed,
                    "path_length": path_length
                }

                # Saving the individual experiment result
                experiment_filename = os.path.join(maze_folder, f"experiment_{algo_name}_{size}_{run}.json")

                with open(experiment_filename, "w") as f:
                    json.dump(experiment_data, f, indent=2)

                algo_results.append(experiment_data)

                # Animating the search path
                if path:
                    animate_path(path, maze, tile, screen, clock)

            overall_results[size][algo_name] = algo_results
            print(f"Completed {algo_name} experiments for {size} maze.")

        # Saving each experiment result as a JSON file
        results_filename = os.path.join(experiments_folder, f"results_{size}.json")
            
        with open(results_filename, "w") as f:
            json.dump(overall_results[size], f, indent = 2)

        print(f"Saved overall results for the {size} maze in {results_filename}.")

        # Pausing before moving to the next maze size
        pygame.time.delay(1000)

    print("All experiments have been completed.")

def main():
    run_experiments()

    pygame.quit()

if __name__ == "__main__":
    main()