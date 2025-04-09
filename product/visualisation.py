# References
## [1] Coder Space, “Python Maze Generator. Depth-First Search,” YouTube, May 05, 2022. https://www.youtube.com/watch?v=Ez7U6jU0q5k (accessed Oct. 26, 2024).
## [2] C. Code, “The Ultimate Introduction to Pygame,” www.youtube.com, Jul. 11, 2021. https://www.youtube.com/watch?v=AY9MnQ4x3zk (accessed Oct. 16, 2024).

import copy
import heapq
import math
import random
import pygame
import time
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from random import choice
from sys import exit
from collections import deque

# Pygame visualisation
tile = 32

pygame.init()
pygame.font.init()
font = pygame.font.SysFont("Arial", 18)

columns = 0
rows = 0

screen = pygame.display.set_mode((800, 600))

strawberry_img = pygame.image.load('Graphics/Items/Fruits/Strawberry.png').convert_alpha()
strawberry_img = pygame.transform.scale(strawberry_img, (tile - 4, tile - 4))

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

        self.has_item = True # Whether a cell has an item

    # So it can be used in sets/dictionaries
    def __hash__(self):
        return hash((self.x, self.y))
    
    def __eq__(self, other):
        if isinstance(other, tuple):
            return (self.x, self.y) == other
        return self.x == other.x and self.y == other.y
    
    def to_dict(self):
        return {"x": self.x, "y": self.y, "walls": self.walls}
    
    def draw_current_cell(self, screen):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, pygame.Color('darkorange'), (x + 2, y + 2, tile - 2, tile - 2))
    
    # Drawing cell walls
    def draw(self, screen):
        x, y = self.x * tile, self.y * tile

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
            rects.append(pygame.Rect((x, y), (self.thickness, tile)))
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
    
    def highlight(self, screen, color=pygame.Color('coral2')):
        x, y = self.x * tile, self.y * tile
        pygame.draw.rect(screen, color, (x + 2, y + 2, tile - 4, tile - 4))

    def draw_item(self, screen, item_img):
        # Drawing the strawberry if it has not been collected
        x = self.x * tile + (tile - item_img.get_width()) // 2
        y = self.y * tile + (tile - item_img.get_height()) // 2

        screen.blit(item_img, (x, y))

    def set_cost(self, enemies, columns, rows):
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

def remove_walls(current, next_cell):
    dx = current.x - next_cell.x
    if dx == 1:
        current.walls['left'] = False
        next_cell.walls['right'] = False
    elif dx == -1:
        current.walls['right'] = False
        next_cell.walls['left'] = False
        
    dy = current.y - next_cell.y
    if dy == 1:
        current.walls['top'] = False
        next_cell.walls['bottom'] = False
    elif dy == -1:
        current.walls['bottom'] = False
        next_cell.walls['top'] = False

# Getting a cell's coordinates
def get_cell(grid_cells, x, y, columns, rows):
    if 0 <= x < columns and 0 <= y < rows:
        return grid_cells[y * columns + x]
    return None

def visual_generate_maze(columns_, rows_, screen, clock):
    global columns, rows
    
    columns = columns_
    rows = rows_
    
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
            cell.draw(screen)

            # If the item is still there (if the cell hasn't been visited)
            if cell.has_item:
                cell.draw_item(screen, strawberry_img)

        # Highlighting the current cell
        current.highlight(screen, pygame.Color("darkorange"))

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
            neighbours.append(get_cell(grid, x, y - 1, columns, rows)) 
        if x < columns - 1:
            neighbours.append(get_cell(grid, x + 1, y, columns, rows)) 
        if y < rows - 1:
            neighbours.append(get_cell(grid, x, y + 1, columns, rows)) 
        if x > 0:
            neighbours.append(get_cell(grid, x - 1, y, columns, rows)) 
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
        if not (0 <= new_x < columns and 0 <= new_y < rows):
                return # Ignore move

        # Checking if the new cell has potentially blocked movement
        current_cell = grid_cells[self.y * columns + self.x]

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
            next_cell = self.path.pop(0) # Gets the next cell to move to
            
            self.x, self.y = next_cell.x, next_cell.y

class Enemy:
    def __init__(self, x, y, image_path="Graphics/Enemies/Enemy 1/Idle (36x30).png", algorithm="UCS"):
        self.x, self.y = x, y
        self.start_x, self.start_y = x, y
        self.image_path = image_path
        self.enemy_surf = pygame.image.load(image_path).convert_alpha()
        self.enemy_surf = pygame.transform.scale(self.enemy_surf, (30, 30))

        self.path = [] # A path for the enemy to follow
        self.last_move_time = 0 # The time of the last move (enemies moving too quickly)
        self.move_delay = 500 # Delay in milliseconds

        self.algorithm = algorithm

        self.last_direction = None # Recording the last move to stop the enemy from undoing their previous move

    def draw(self, screen):
        screen.blit(self.enemy_surf, (self.x * tile, self.y * tile))

    def move(self, grid):
        current_time = pygame.time.get_ticks()

        if self.path and current_time - self.last_move_time >= self.move_delay:
            
            next_cell = self.path.pop(0)

            # Determining move direction based on the difference
            dx = next_cell.x - self.x
            dy = next_cell.y - self.y

            if dx == 1:
                self.last_direction = "East"

            elif dx == -1:
                self.last_direction = "West"

            elif dy == 1:
                self.last_direction = "South"

            elif dy == -1:
                self.last_direction = "North"

            self.x, self.y = next_cell.x, next_cell.y

            self.last_move_time = current_time

    def adversarial_move(self, dx, dy, grid_cells):
        new_x, new_y = self.x + dx, self.y + dy

        if not (0 <= new_x < columns and 0 <= new_y < rows):
            return
        
        current_cell = grid_cells[self.y * columns + self.x]

        if dx == 1 and not current_cell.walls["right"]:
                self.x = new_x

        elif dx == -1 and not current_cell.walls["left"]:
            self.x = new_x

        elif dy == 1 and not current_cell.walls["bottom"]:
            self.y = new_y

        elif dy == -1 and not current_cell.walls["top"]:
            self.y = new_y

    # Wandering for enemies
    def calculate_random_move(self, grid):
        current_cell = get_cell(grid, self.x, self.y, columns, rows)
        neighbours = get_neighbours(grid, current_cell)

        # Filtering out the opposite move if it ispossible
        if self.last_direction is not None:
            opposite = {'North': 'South', 'South': 'North', 'East': 'West', 'West': 'East'}

            # Determining the cell corresponding to the opposite move
            offsets = {'North': (0, -1), 'South': (0, 1), 'East': (1, 0), 'West': (-1, 0)}

            opp_direction = opposite[self.last_direction]
            opp_offset = offsets[opp_direction]

            opposite_cell = get_cell(grid, self.x + opp_offset[0], self.y + opp_offset[1], columns, rows)
    
            if opposite_cell in neighbours and len(neighbours) > 1:
                neighbours.remove(opposite_cell)

        if neighbours:
            self.path = [random.choice(neighbours)]
        else:
            self.path = []

    def calculate_path(self, grid, target):
        # If the enemy is too close to the player then move away from the player
        if euclidean_distance(self.x, self.y, player.x, player.y) < 3:
            current_cell = get_cell(grid, self.x, self.y, columns, rows)
            neighbours = get_neighbours(grid, current_cell)

            # Choosing the neighbour that gets the enemy away from the player
            if neighbours:
                target_cell = max(neighbours, key=lambda cell: euclidean_distance(cell.x, cell.y, player.x, player.y))
                self.path = [target_cell]

            else:
                self.path = []
        
        else:
            start_cell = get_cell(grid, self.x, self.y, columns, rows)
            target_cell = get_cell(grid, target.x, target.y, columns, rows)
            self.path = astar_search(grid, start_cell, target_cell, heuristic_enemy)

def heuristic_enemy(cell, goal):
    return abs(cell.x - goal.x) + abs(cell.y - goal.y)

_path_cache = {} # For using A* pathfinding

def astar_search(grid, start, goal, heuristic, use_cache=True):
    cache_key = (start.x, start.y, goal.x, goal.y)

    if use_cache and cache_key in _path_cache:
        return _path_cache[cache_key]
    
    open_list = []

    heapq.heappush(open_list, (heuristic(start, goal), 0, start, [start]))

    visited = {}

    while open_list:
        priority, cost, current, path = heapq.heappop(open_list)

        if current == goal:
            if use_cache:
                _path_cache[cache_key] = path
            return path
        
        if current in visited and visited[current] <= cost:
            continue

        visited[current] = cost

        for neighbour in get_neighbours(grid, current):
            step_cost = 1
            
            new_cost = cost + step_cost

            new_priority = new_cost + heuristic(neighbour, goal)
            heapq.heappush(open_list, (new_priority, new_cost, neighbour, path + [neighbour]))

    _path_cache[cache_key] = path # Caching the result

    return path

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

def get_neighbours(grid, cell):
    neighbours = []

    x, y = cell.x, cell.y

    if not cell.walls["top"]:
        neighbours.append(get_cell(grid, x, y - 1, columns, rows))
    if not cell.walls["right"]:
        neighbours.append(get_cell(grid, x + 1, y, columns, rows))
    if not cell.walls["bottom"]:
        neighbours.append(get_cell(grid, x, y + 1, columns, rows))
    if not cell.walls["left"]:
        neighbours.append(get_cell(grid, x - 1, y, columns, rows))
    return [n for n in neighbours if n is not None]

def dfs_search(grid, start, goal):
    stack = [(start, [start])] # Stack the paths to be explored. (Priority, current cell, path)
    visited = set() # A set to track the visited cells

    while stack:
        current, path = stack.pop()

        if current == goal:
            return path # If the goal is reached, return the path
        
        if current in visited:
            continue # Skip visited cells

        visited.add(current) 

        for neighbour in get_neighbours(grid, current):
            if neighbour not in path and neighbour not in visited:
                stack.append((neighbour, path + [neighbour]))

    return [] # If no path is found, return an empty one

def bfs_search(grid, start, goal):

    queue = deque([(start, [start])])
    visited = set()

    while queue:
        current, path = queue.popleft()
        if current == goal:
            return path
        
        if current in visited:
            continue

        visited.add(current)

        for neighbour in get_neighbours(grid, current):
            if neighbour not in visited:
                queue.append((neighbour, path + [neighbour]))

    return []
    
def ucs_search(grid, start, goal):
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

        for neighbour in get_neighbours(grid, current):
            step_cost = 1 + neighbour.cost # If the enemy is close, include extra cost
            heapq.heappush(heap, (cost + step_cost, neighbour, path + [neighbour]))

    return []
    
def greedy_search(grid, start, goal, heuristic=lambda cell, goal: abs(cell.x - goal.x) + abs(cell.y - goal.y)):

    open_list = []

    heapq.heappush(open_list, (heuristic(start, goal), start, [start]))

    visited = set()

    while open_list:
        h, current, path = heapq.heappop(open_list)

        if current == goal:
            return path
        
        if current in visited:
            continue

        visited.add(current)

        for neighbour in get_neighbours(grid, current):
            if neighbour not in visited:
                heapq.heappush(open_list, (heuristic(neighbour, goal), neighbour, path + [neighbour]))

    return []

# A* four corners

def astar_corners_search(grid, start, corners, heuristic): # Each state = tuple (current_cell, frozenset of visited_corners)
    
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
        current_cell, visited_set = current_state

        # If all corners are visited, reconstruct the path
        if visited_set == goal_visited:
            return reconstruct_path(came_from, current_state)

        # Visit the neighbouring cells
        for neighbour in get_neighbours(grid, current_cell):
            step_cost = 1 + neighbour.cost
            new_cost = cost_so_far[current_state] + step_cost # The cost to move to a neighbour taking in to account enemy proximity
            
            new_visited = visited_set

            if neighbour in corners:
                new_visited = visited_set.union({neighbour})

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

# Item collection functions

# Generating a full path to get to every cell using A*
def astar_collect_items(grid, start_cell):

    remaining = set(grid)

    if start_cell in remaining:
        remaining.remove(start_cell)

    overall_path = [start_cell]

    current = start_cell

    while remaining:
        best_path = None
        best_length = float('inf')
        best_target = None

        for target in remaining:
            path = astar_search(grid, current, target, lambda cell, goal: abs(cell.x - goal.x) + abs(cell.y - goal.y))

            if path and len(path) < best_length:

                best_length = len(path)

                best_path = path

                best_target = target

        if best_path is None:
            break

        overall_path.extend(best_path[1:]) # Don't duplicate the current cell

        current = best_target

        remaining.remove(best_target)

    return overall_path

# Greedy best-first search to get to every cell
def greedy_collect_items(grid, start_cell):

    remaining = set(grid)

    if start_cell in remaining:
        remaining.remove(start_cell)

    overall_path = [start_cell]

    current = start_cell

    while remaining:
        best_path = None
        best_length = float('inf')
        best_target = None

        for target in remaining:
            path = greedy_search(grid, current, target)

            if path and len(path) < best_length:
                best_length = len(path)
                best_path = path
                best_target = target

        if best_path is None:
            break

        overall_path.extend(best_path[1:])
        current = best_target

        remaining.remove(best_target)

    return overall_path
    
# Highlighting the cells if a search path has been found
def animate_path(player, enemies, grid, screen, clock):
    while player.path:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        for enemy in enemies:
            enemy.move(grid)

        for cell in grid:
            cell.set_cost(enemies, columns, rows)

        player.follow_path()

        # If player goes to a cell with an item, collect the item
        current_cell = get_cell(grid, player.x, player.y, columns, rows)

        if current_cell and current_cell.has_item:
            current_cell.has_item = False

        screen.fill(pygame.Color("darkslategray"))

        for cell in grid:
            cell.draw(screen)
            if cell.has_item:
                cell.draw_item(screen, strawberry_img)

            current_cell.highlight(screen, pygame.Color("coral"))

        player.draw(screen)

        for enemy in enemies:
            enemy.draw(screen)

        pygame.display.update()

        clock.tick(60) # Change this to speed up everything

    player.path = [] # After the player has been animated, remove the path

def visualise_path(path):
    if not path:
        print("No path.")
        return
    
    global player
    player.path = path

    # draw_grid(grid_cells, player, [enemy1, enemy2, enemy3])

    for step in path:
        # player.follow_path()
        step.highlight(screen, pygame.Color("coral3"))
        draw_grid(grid_cells, player, [enemy1, enemy2, enemy3])

def draw_grid(grid_cells, player, enemies, screen):
    for cell in grid_cells:
        cell.draw(screen)
        if cell.has_item:
            cell.draw_item(screen, strawberry_img)

    for step in player.path:
        step.highlight(pygame.Color("coral3"))

    player.draw(screen)
    
    for enemy in enemies:
        enemy.draw(screen)
    pygame.display.update()

def euclidean_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def draw_timer(screen, elapsed_time):
    timer_text = font.render(f"Time: {elapsed_time:.5f}s", True, pygame.Color('white'))
    screen.blit(timer_text, (10, 10)) # Draw the timer in the top-left corner

#Computing the Manhattan distance between two positions
def manhattanDistance(pos1, pos2):
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

# Reflex agent for a maze game with multiple agents, trying to visit all cells while avoiding opponents. If the agent gets too close, avoid a move that brings the player closer to the agent.
class ReflexAgent:

    def __init__(self, index=0):
        self.index = index
        self.visited = set() # Tracking visited hashable positions

    # Returning the chosen action per term
    def getAction(self, gameState):

        # Getting the current position of the agent and marking it as visited
        currentPosition = gameState.getAgentPosition(self.index)
        self.visited.add(currentPosition)

        # Getting legal moves for the agent
        legalMoves = gameState.getLegalActions(self.index)
        if not legalMoves:
            return "Stop" # If there are no legal moves
        
        # Choosing a random move as the player keeps getting trapped by enenmies
        if random.random() < 0.1:
            return random.choice(legalMoves)
        
        # Scoring the possible moves using the evaluation function
        scores = [self.evaluation(gameState, action) for action in legalMoves]
        bestScore = max(scores)

        # Choosing between the moves that have the best score
        bestIndices = [i for i in range(len(scores)) if scores[i] == bestScore]
        chosenIndex = random.choice(bestIndices)
        chosenAction = legalMoves[chosenIndex]

        return chosenAction
    
    # Looking at a potential action by determining the result before it is enacted by looking at the Manhattan distance and the possible penalty if it is moved closer to an opponent
    def evaluation(self, gameState, action):

        # Getting the chosen game state after the action has been taken
        successor = gameState.generateSuccessor(self.index, action)
        newPosition = successor.getAgentPosition(self.index)

        # Getting the cell corresponding to the new position
        current_cell = get_cell(gameState.maze, newPosition[0], newPosition[1], columns, rows)

        # Determining the distance to the nearest unvisited cell
        allCells = successor.getAllCells() # Listing all the cells in the maze

        # Computing the effective distance as the Reflex Agent was not smart enough to take walls in to account
        def effective_distance(pos):
            # Manhattan distance
            d = manhattanDistance(newPosition, pos)
            penalty = 0

            # Determining the horizontal direction
            if newPosition[0] < pos[0]:
                # Going right but if the right wall is closed then add a penalty
                if current_cell.walls["right"]:
                    penalty += 100

            elif newPosition[0] > pos[0]:
                if current_cell.walls["left"]:
                    penalty += 100

            # Determining the vertical direction.
            if newPosition[1] < pos[1]:
                if current_cell.walls["bottom"]:
                    penalty += 100

            elif newPosition[1] > pos[1]:
                if current_cell.walls["top"]:
                    penalty += 100
                    
            return d + penalty

        unvisited = [cell for cell in allCells if cell not in self.visited]

        if unvisited:
            distances = [manhattanDistance(newPosition, cell) for cell in unvisited]
            minDistance = min(distances)

        else:
            # If all the cells have been visited, the remaining cell must be visited so the minDistance is 0
            minDistance = 0

        # If the agent is too close to any opponents, add a penalty
        opponentPenalty = 0
        opponentPositions = successor.getOpponentPositions()
        for oppPos in opponentPositions:
            d = manhattanDistance(newPosition, oppPos)

            if d == 0:
                # If an opponent is at the same position, add a very big penalty
                opponentPenalty += 1000
            elif d < 3:
                # If the opponent is close, increase the penalty so that being within 2 cells is very very very bad
                opponentPenalty += (3 - d) * 100

        # Exploration bonus to give incentive to explore
        if newPosition not in self.visited:
            explorationBonus = 100
        else:
            explorationBonus = 0

        # Score is high for moves with the smallest distance to unvisited cells and moves that stay far away from opponents. A lower distance/penalty gets a higher score
        score = -minDistance - opponentPenalty - effective_distance(newPosition) + explorationBonus
        return score     

# Game state class for minmax adversarial (multi-agent) search
class MinmaxGameState:

    # Assuming that each cell's item status is part of the state and that maze is a list of cells and each cell has "has_item"
    def __init__(self, maze, player, opponents):
        self.maze = maze
        self.player = player
        self.opponents = opponents

    def getPlayerPosition(self):
        return (self.player.x, self.player.y)
    
    def getOpponentPositions(self):
        return [(op.x, op.y) for op in self.opponents]
    
    def getItemsPositions(self):
        # Returning positions (x,y) for the cells which still have an item
        return [(cell.x, cell.y) for cell in self.maze if cell.has_item]
    
    def getRemainingItemsCount(self):
        return sum(1 for cell in self.maze if cell.has_item)
    
    # agentIndex 0 is a player and 1 and above are opponents
    def getLegalActions(self, agentIndex):
        actions = []

        if agentIndex == 0:
            x, y = self.player.x, self.player.y

        else:
            # Using the current position for the opponents
            op = self.opponents[agentIndex - 1]
            x, y = op.x, op.y

        current_cell = get_cell(self.maze, x, y, columns, rows)

        if current_cell:

            if not current_cell.walls["right"]:
                actions.append("East")

            if not current_cell.walls["top"]:
                actions.append("North")

            if not current_cell.walls["left"]:
                actions.append("West")

            if not current_cell.walls["bottom"]:
                actions.append("South")

            # Do not reverse to the previous cell if there are alternatives
            if agentIndex == 0 and len(self.player.path) >= 2: # Checking if there is movement history
                last_cell = self.player.path[-2]

                dx = x - last_cell.x
                dy = y - last_cell.y

                # Not wanting to do reverse actions
                reverse_actions = []

                if dx == 1: 
                    reverse_actions.append("West")
                elif dx == -1:
                    reverse_actions.append("East")
                if dy == 1:
                    reverse_actions.append("North")
                elif dy == -1:
                    reverse_actions.append("South")

                if reverse_actions:
                    filtered_actions = [a for a in actions if a not in reverse_actions]
                    if filtered_actions:
                        actions = filtered_actions

                return actions

        return actions
    
    # Copying players and opponents.
    def generateSuccessor(self, agentIndex, action):

        # Cloning the maze so the changes of the items (whether they exist within a cell or not) are independent
        new_maze = copy.deepcopy(self.maze)
        
        # Cloning the player using the Player class
        new_player = Player(self.player.x, self.player.y)
        new_player.path = [cell for cell in self.player.path]

        # Cloning opponents as Enemies
        new_opponents = []

        for op in self.opponents:
            # Using the Enemy class for opponents
            
            new_op = Enemy(op.x, op.y, op.image_path, algorithm=op.algorithm)
            new_op.path = [get_cell(new_maze, cell.x, cell.y, columns, rows) for cell in op.path]

            new_op.last_move_time = op.last_move_time

            new_opponents.append(new_op)

        # Creating a new state
        new_state = MinmaxGameState(new_maze, new_player, new_opponents)

        # Applying the action for the agent
        if agentIndex == 0:

            if action == "North":
                new_player.move(0, -1, self.maze)

            elif action == "South":
                new_player.move(0, 1, self.maze)

            elif action == "East":
                new_player.move(1, 0, self.maze)

            elif action == "West":
                new_player.move(-1, 0, self.maze)

            new_cell = get_cell(self.maze, new_player.x, new_player.y, columns, rows)
            if new_cell:
                new_player.path.append(new_cell)

            # If there is an item, collect it :D
            current = get_cell(new_maze, new_player.x, new_player.y, columns, rows)

            if current and current.has_item:
                current.has_item = False

            return new_state # Always returning the new state
        
        else:
            # For an opponent
            op = new_state.opponents[agentIndex - 1]

            if action == "North":
                op.adversarial_move(0, -1, self.maze)

            elif action == "South":
                op.adversarial_move(0, 1, self.maze)

            elif action == "East":
                op.adversarial_move(1, 0, self.maze)

            elif action == "West":
                op.adversarial_move(-1, 0, self.maze)

            return new_state
        
# Returns a tuple of the score and action for the current agent
def minmax_search(state, depth, agentIndex, totalAgents, visited=None):

    # Terminal if the depth 0 or there are no legal moves
    legalActions = state.getLegalActions(agentIndex)

    if depth <= 0 or not legalActions:
        return evaluation_function(state), None
    
    # Determining the next agent and the next depth
    nextAgent = (agentIndex + 1) % totalAgents
    
    if nextAgent == 0:
        nextDepth = depth - 1
    else:
        nextDepth = depth

    if agentIndex == 0:
        # Maximising the player
        bestScore = -float('inf')
        bestAction = None

        action_scores = []

        for action in legalActions:
            successor = state.generateSuccessor(agentIndex, action)

            if successor is None:
                continue

            score, _ = minmax_search(successor, nextDepth, nextAgent, totalAgents, visited)

            action_scores.append((score, action))

            # Sorting by the score and want to move forward
            action_scores.sort(reverse=True, key=lambda x: x[0])

            bestScore, bestAction = action_scores[0]

            if score > bestScore:
                bestScore = score
                bestAction = action
        
        return bestScore, bestAction
    
    else:
        # Minimise the opponent
        bestScore = float('inf')
        bestAction = None

        for action in legalActions:
            successor = state.generateSuccessor(agentIndex, action)

            if successor is None:
                continue

            score, _ = minmax_search(successor, nextDepth, nextAgent, totalAgents, visited)

            if score < bestScore:
                bestScore = score
                bestAction = action

        return bestScore, bestAction
        
# Uses the number of the remaining items, Manhattan distance to the closest remaining item, enemy proximity penalty
def evaluation_function(state):

    playerPos = state.getPlayerPosition()

    items = state.getItemsPositions()
    itemsLeft = state.getRemainingItemsCount()

    closestItemDist = 0

    item_penalty = itemsLeft * 5000

    path = state.player.path
    unique_cells = len({(c.x, c.y) for c in path})

    visit_counts = {}
    for cell in path:
        key = (cell.x, cell.y)

        visit_counts[key] = visit_counts.get(key, 0) + 1

        revisit_penalty = sum((count ** 3) * 1000 for count in visit_counts.values())


    # Closest item distance is calculated using A* path length instead of Manhattan to consider walls
    if items:
        start_cell = get_cell(state.maze, playerPos[0], playerPos[1], columns, rows)
        
        closest_dist = float('inf')

        reachable = False
        
        for item_pos in items:
            item_cell = get_cell(state.maze, item_pos[0], item_pos[1], columns, rows)
            
            path = astar_search(state.maze, start_cell, item_cell, heuristic_enemy, use_cache=False)
            
            if path:
                reachable = True
                if len(path) < closest_dist:
                    closest_dist = len(path)
        
        if reachable:
            closestItemDist = closest_dist 
        else:
            closestItemDist = 10000 # Punishment if there are no reachable items

    # Penalising recent position visits
    recent_positions = state.player.path[-5:] # Tracking the last 5 positions
    position_penalty = sum(5000 for pos in recent_positions if pos == playerPos)

    # Penalising visits to the current position
    total_visits = state.player.path.count((player.x, player.y))
    total_visit_penalty = (total_visits ** 2) * 10000

    # Penalties for backtracking repeatedly
    consecutive_penalty = 0
    if len(recent_positions) >= 2 and recent_positions.count(playerPos) > 2:
        consecutive_penalty = 200000  # 3+ repeats gives a heavy penalty

    # Do not stay in empty cells
    current_cell = get_cell(state.maze, playerPos[0], playerPos[1], columns, rows)
    empty_cell_penalty = 500 if (current_cell and not current_cell.has_item) else 0

    # Penalties for backtracking
    backtrack_penalty = 0

    if len(state.player.path) > 2:
        previous_cell = state.player.path[-2]

        if (player.x, player.y) == (previous_cell.x, previous_cell.y):
            backtrack_penalty = 20000

    # Exploration bonus
    unique_positions = len(set(state.player.path))
    exploration_bonus = unique_positions * 500

    # Penalty for being in cells that the opponents are moving towards
    opponent_path_penalty = 0

    for op in state.opponents:
        if op.path:
            next_op_cell = op.path[0]

            if manhattanDistance(playerPos, (next_op_cell.x, next_op_cell.y)) < 3:
                opponent_path_penalty += 500

    direction_penalty = 0

    if len(state.player.path) >= 2:
        current_dir = (player.x - state.player.path[-2].x, player.y - state.player.path[-2].y)
        prev_dir = (state.player.path[-2].x - state.player.path[-3].x, state.player.path[-2].y - state.player.path[-3].y) if len(state.player.path) >=3 else (0,0)
        if current_dir == (-prev_dir[0], -prev_dir[1]):
            direction_penalty = 30000  # Adding a heavy penalty for reversing direction

    # There are still loops. Trying to implement a cycle detector to stop it!
    cycle_penalty = 0
    path = state.player.path
    if len(path) >= 6:
        last_six = path[-6:]

        if last_six[0] == last_six[3] and last_six[1] == last_six[4] and last_six[2] == last_six[5]:
            cycle_penalty = 150000

    score = (-itemsLeft*1000 - closestItemDist*500 + exploration_bonus - position_penalty - backtrack_penalty*2 - consecutive_penalty - empty_cell_penalty - opponent_path_penalty + total_visit_penalty - direction_penalty - cycle_penalty + unique_cells*6000 - item_penalty)

    return score

class MinmaxAgent:
    def __init__(self, depth=2):
        self.depth = depth

    # Returning the best action for agent index 0 which is the player
    def getAction(self, state, totalAgents):
        score, action = minmax_search(state, self.depth, 0, totalAgents)

        return action
    
# Minmax adversarial search experiments
def run_minmax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, numOpponents, clock, screen):
    # Assuming that the opponents list has numOpponents opponents

    overall_minmax_results = []

    player.path = []

    # Setting up the agents where 0 is player and 1+ numOpponents are opponents
    totalAgents = 1 + numOpponents

    # Creating a MinMax agent for the player
    minmax_agent = MinmaxAgent(depth=2)

    # Maze skip timeout setting based on maze size and how many opponents there are
    size_timeouts = {
        "small": {1: 60, 2: 90, 3: 120},
        "medium": {1: 60, 2: 90, 3: 120},
        "large": {1: 60, 2: 90, 3: 120}
    }
    
    # Determining maze size category
    if cols <= 10 and rows <= 10:
        size = "small"
    elif cols <= 17 and rows <= 17:
        size = "medium"
    else:
        size = "large"
    
    timeout = 90

    # Running 100 experiments
    for run in range(1, 2):

        print(f"Starting the Minmax run {run} with {numOpponents} opponents.")

        # Hiding the enemies that aren't used (because when testing they appear anyway)
        for op in enemies[numOpponents:]:
            op.x = -100
            op.y = -100

        # Resetting the player and opponent positions
        player.x = start_cell.x
        player.y = start_cell.y

        # Resetting items on the maze
        for cell in maze:
            cell.has_item = True

        # The start cell should not have an item
        start_cell = get_cell(maze, start_cell.x, start_cell.y, cols, rows)
        if start_cell:
            start_cell.has_item = False

        # Having a counter for remaining items
        remaining_items = sum(1 for cell in maze if cell.has_item)

        # Resetting opponents positions
        for i, op in enumerate(enemies[:numOpponents]):
            op.x = op.start_x
            op.y = op.start_y
            op.last_move_time = 0

        # Creating the initial state
        state = MinmaxGameState(maze, player, enemies[:numOpponents])

        minmax_path = []

        max_steps = cols * rows * 4

        steps = 0

        run_start = time.time()

        while steps < max_steps and any(cell.has_item for cell in maze):

            if time.time() - run_start > timeout:
                print(f"Run {run} exceeded {timeout}s timeout.")
                break

            action = minmax_agent.getAction(state, totalAgents)

            if action is None:
                break

            # Applying the action for the player turn
            state = state.generateSuccessor(0, action)

            # Recording the new player cell
            newPos = state.getPlayerPosition()

            cell = get_cell(maze, newPos[0], newPos[1], cols, rows)

            minmax_path.append(cell)

            # If player is on a cell, remove the item from it
            if cell and cell.has_item:
                cell.has_item = False

            # For each opponent, choosing a random legal move
            for agentIndex in range(1, totalAgents):
                legal = state.getLegalActions(agentIndex)

                if legal:
                    oppAction = random.choice(legal)
                    state = state.generateSuccessor(agentIndex, oppAction)

            steps += 1

            # Visualising the current state
            screen.fill(pygame.Color("darkslategray"))

            for cell in maze:
                cell.draw(screen)

                if cell.has_item:
                    cell.draw_item(screen, strawberry_img)

            current = get_cell(maze, state.getPlayerPosition()[0], state.getPlayerPosition()[1], cols, rows)
            
            if current:
                current.highlight(screen, pygame.Color("coral"))

            # Drawing the state player and the opponents which are separate from the global player
            temp_player = state.player

            temp_player.draw(screen)

            for op in state.opponents[:numOpponents]:
                op.draw(screen)

            pygame.display.update()
            clock.tick(60)

        pygame.display.update()

        run_elapsed = time.time() - run_start

        experiment_data = {"run": run, "time": run_elapsed, "path_length": len(minmax_path)}
        experiment_filename = os.path.join(maze_folder, f"experiment_Minmax_{numOpponents}Opp_{run}.json")
        
        with open(experiment_filename, "w") as f:
            json.dump(experiment_data, f, indent=2)
        
        overall_minmax_results.append(experiment_data)

        # Updating the global player and enemies positions
        # player.x, player.y = state.getPlayerPosition()

        for i, op in enumerate(state.opponents):
            enemies[i].x, enemies[i].y = op.x, op.y
            enemies[i].path = [get_cell(maze, cell.x, cell.y, cols, rows) for cell in op.path]
        
        # Setting and animating the player path
        # player.path = minmax_path.copy()
        # animate_path(player, enemies[:numOpponents], maze, screen, clock)
        player.path = []

        # if run_elapsed > 60:
        #     print(f"Experiment with {numOpponents} opponents exceeded 60 seconds. Skipping this experiment.")
        #     break

    return overall_minmax_results

# Alpha-beta search
def alpha_beta_search(state, depth, agentIndex, totalAgents, alpha, beta):
    legalActions = state.getLegalActions(agentIndex)

    # Do not go over the maximum depth or if there are no legal actions available
    if depth == 0 or not legalActions:
        return evaluation_function(state), None
    
    # Determining the next agent and the decrementation of the depth
    nextAgent = (agentIndex + 1) % totalAgents

    if nextAgent == 0:
        nextDepth = depth - 1
    else:
        nextDepth = depth

    # Maximising the agent (player)
    if agentIndex == 0:
        bestScore = -float('inf')
        bestAction = None

        for action in legalActions:
            successor = state.generateSuccessor(agentIndex, action)

            score, _ = alpha_beta_search(successor, nextDepth, nextAgent, totalAgents, alpha, beta)

            if score > bestScore:
                bestScore = score
                bestAction = action

            alpha = max(alpha, bestScore)

            if beta <= alpha: # Pruning the branch
                break

        return bestScore, bestAction
    
    # Minimising the agents (opponents)
    else:
        bestScore = float('inf')
        bestAction = None

        for action in legalActions:
            successor = state.generateSuccessor(agentIndex, action)

            score, _ = alpha_beta_search(successor, nextDepth, nextAgent, totalAgents, alpha, beta)

            if score < bestScore:
                bestScore = score
                bestAction = action

            beta = min(beta, bestScore)

            if beta <= alpha: # Pruning the branch
                break

        return bestScore, bestAction
    
# Using this class to test for alpha-beta instead of the minmax algorithm
class AlphaBetaAgent:
    def __init__(self, depth=2):
        self.depth=depth

    def getAction(self, state, totalAgents):
        score, action = alpha_beta_search(state, self.depth, 0, totalAgents, -float('inf'), float('inf'))

        return action
    
# Running the experiments for alpha-beta pruning
def run_alphabeta_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, numOpponents, clock, screen):
    overall_alphabeta_results = []

    # Total agents - the player is represented by 0 + the number of opponents
    totalAgents = 1 + numOpponents

    # An alpha-beta agent for the player
    alphabeta_agent = AlphaBetaAgent(depth=2)

    # Maze skip timeout setting based on maze size and how many opponents there are
    size_timeouts = {
        "small": {1: 60, 2: 90, 3: 120},
        "medium": {1: 60, 2: 90, 3: 120},
        "large": {1: 60, 2: 90, 3: 120}
    }
    
    # Determining maze size category
    if cols <= 10 and rows <= 10:
        size = "small"
    elif cols <= 17 and rows <= 17:
        size = "medium"
    else:
        size = "large"
    
    timeout = 90

    # Running the multiple experiments
    for run in range(1, 2):

        print(f"Starting the Alpha-Beta run {run} with {numOpponents} opponents.")

        # Resetting the player position and the maze items
        player.x = start_cell.x
        player.y = start_cell.y

        for cell in maze:
            cell.has_item = True

        # Resetting the opponent positions
        for i, op in enumerate(enemies[:numOpponents]):
            op.x = op.start_x
            op.y = op.start_y
            op.last_move_time = 0

        # Creating the initial state using only the amount of opponents required (eg for 1 opponent, then 2, then 3)
        state = MinmaxGameState(maze, player, enemies[:numOpponents])

        alphabeta_path = []

        max_steps = cols * rows * 4

        steps = 0

        run_start = time.time()

        # The start cell should not have an item
        start_cell = get_cell(maze, start_cell.x, start_cell.y, cols, rows)
        if start_cell:
            start_cell.has_item = False

        while state.getRemainingItemsCount() > 0 and steps < max_steps:

            # Timeout for if alpha-beta runs for too long
            if time.time() - run_start > timeout:
                print(f"Run {run} exceeded {timeout}s timeout.")
                break

            # Getting the action for the player using alpha-beta search
            action = alphabeta_agent.getAction(state, totalAgents)

            if action is None:
                break

            state = state.generateSuccessor(0, action)

            newPos = state.getPlayerPosition()

            cell = get_cell(maze, newPos[0], newPos[1], cols, rows)

            alphabeta_path.append(cell)

            # If player is on a cell, remove the item from it
            if cell and cell.has_item:
                cell.has_item = False

            # Choosing a random legal move for each opponent
            for agentIndex in range(1, totalAgents):
                legal = state.getLegalActions(agentIndex)

                if legal:
                    oppAction = random.choice(legal)
                    state = state.generateSuccessor(agentIndex, oppAction)

            steps += 1

            # Visualisation of the current state
            screen.fill(pygame.Color("darkslategray"))

            for cell in maze:
                cell.draw(screen)

                if cell.has_item:
                    cell.draw_item(screen, strawberry_img)

            current = get_cell(maze, state.getPlayerPosition()[0], state.getPlayerPosition()[1], cols, rows)

            if current:
                current.highlight(screen, pygame.Color("coral"))

            # Drawing the player and the opponents that are being used
            temp_player = state.player
            temp_player.draw(screen)

            for op in state.opponents[:numOpponents]:
                op.draw(screen)

            pygame.display.update()
            clock.tick(60)

        run_elapsed = time.time() - run_start

        experiment_data = {
            "run": run,
            "time": run_elapsed,
            "path_length": len(alphabeta_path)
        }

        experiment_filename = os.path.join(maze_folder, f"experiment_AlphaBeta_{numOpponents}Opp_{run}.json")

        with open(experiment_filename, "w") as f:
            json.dump(experiment_data, f, indent=2)

        overall_alphabeta_results.append(experiment_data)

        # Updating the global positions from the state
        # player.x, player.y = state.getPlayerPosition()

        for i, op in enumerate(state.opponents):
            enemies[i].x, enemies[i].y = op.x, op.y

        # Animating the final path
        # player.path = alphabeta_path.copy()
        # animate_path(player, enemies[:numOpponents], maze, screen, clock)

    return overall_alphabeta_results

class ExpectimaxAgent:
    def __init__(self, depth=2):
        self.depth = depth

    def getAction(self, state, totalAgents):
        score, action = expectimax_search(state, self.depth, 0, totalAgents)
        return action
    
def expectimax_search(state, depth, agentIndex, totalAgents):
    legal_actions = state.getLegalActions(agentIndex)

    if depth <= 0 or not legal_actions:
        return evaluation_function(state), None
    
    if agentIndex == 0: # Player
        best_value = -float('inf')
        best_action = None

        for action in legal_actions:
            successor = state.generateSuccessor(agentIndex, action)
            
            next_agent = (agentIndex + 1) % totalAgents

            if next_agent == 0:
                new_depth = depth - 1
            else:
                new_depth = depth

            value, _ = expectimax_search(successor, new_depth, next_agent, totalAgents)

            if value > best_value:
                best_value = value
                best_action = action

        return best_value, best_action
    
    else: # Opponent
        expected_value = 0.0

        num_actions = len(legal_actions)

        if num_actions == 0:
            return evaluation_function(state), None
        
        prob = 1.0 / num_actions

        for action in legal_actions:
            successor = state.generateSuccessor(agentIndex, action)

            next_agent = (agentIndex + 1) % totalAgents

            if next_agent == 0:
                new_depth = depth - 1
            else:
                new_depth = depth

            value, _ = expectimax_search(successor, new_depth, next_agent, totalAgents)

            expected_value += prob * value

        return expected_value, None
    
# Expectimax experiments
def run_expectimax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, numOpponents, clock, screen):
    overall_expectimax_results = []

    player.path = []
    totalAgents = 1 + numOpponents
    expectimax_agent = ExpectimaxAgent(depth=2)

    size_timeouts = {
        "small": {1: 60, 2: 90, 3: 120},
        "medium": {1: 60, 2: 90, 3: 120},
        "large": {1: 60, 2: 90, 3: 120}
    }

    if cols <= 10 and rows <= 10:
        size = "small"
    elif cols <= 17 and rows <= 17:
        size = "medium"
    else:
        size = "large"
    
    timeout = 90

    for run in range(1, 2):
        print(f"Starting Expectimax run {run} with {numOpponents} opponents.")

        for op in enemies[numOpponents:]:
            op.x, op.y = -100, -100

        player.x, player.y = start_cell.x, start_cell.y
        for cell in maze:
            cell.has_item = True
        start_cell = get_cell(maze, start_cell.x, start_cell.y, cols, rows)
        if start_cell:
            start_cell.has_item = False

        for i, op in enumerate(enemies[:numOpponents]):
            op.x, op.y = op.start_x, op.start_y
            op.last_move_time = 0

        state = MinmaxGameState(maze, player, enemies[:numOpponents])
        expectimax_path = []
        steps, max_steps = 0, cols * rows * 4
        run_start = time.time()

        while steps < max_steps and any(cell.has_item for cell in maze):
            # Timeout for if alpha-beta runs for too long
            if time.time() - run_start > timeout:
                print(f"Run {run} exceeded {timeout}s timeout.")
                break

            action = expectimax_agent.getAction(state, totalAgents)
            if not action:
                break

            state = state.generateSuccessor(0, action)
            new_pos = state.getPlayerPosition()
            cell = get_cell(maze, new_pos[0], new_pos[1], cols, rows)
            expectimax_path.append(cell)
            if cell and cell.has_item:
                cell.has_item = False

            for agent_idx in range(1, totalAgents):
                legal = state.getLegalActions(agent_idx)
                if legal:
                    opp_action = random.choice(legal)
                    state = state.generateSuccessor(agent_idx, opp_action)

            steps += 1
            
            # Visualising the current state
            screen.fill(pygame.Color("darkslategray"))

            for cell in maze:
                cell.draw(screen)

                if cell.has_item:
                    cell.draw_item(screen, strawberry_img)

            current = get_cell(maze, state.getPlayerPosition()[0], state.getPlayerPosition()[1], cols, rows)
            
            if current:
                current.highlight(screen, pygame.Color("coral"))

            # Drawing the state player and the opponents which are separate from the global player
            temp_player = state.player

            temp_player.draw(screen)

            for op in state.opponents[:numOpponents]:
                op.draw(screen)

            pygame.display.update()
            clock.tick(60)

        pygame.display.update()

        run_elapsed = time.time() - run_start
        experiment_data = {
            "run": run,
            "time": run_elapsed,
            "path_length": len(expectimax_path)
        }
        overall_expectimax_results.append(experiment_data)

    return overall_expectimax_results

# Running experiments
def run_experiments():
    global screen, clock, columns, rows, player
    
    random.seed(42)

    maze_sizes = {"small": (321, 321), "medium": (545, 545), "large": (865, 865)}

    overall_results = {}
    experiments_folder = "experiments"
    os.makedirs(experiments_folder, exist_ok=True)

    for size, (maze_width, maze_height) in maze_sizes.items():
        cols = maze_width // tile
        rows = maze_height // tile

        print(f"Generating {size} maze ({cols} columns x {rows} rows.)")

        # Setting the display for the current maze size
        screen = pygame.display.set_mode((cols * tile, rows * tile))

        pygame.display.set_caption(f"Maze Generation: {size}")

        clock = pygame.time.Clock()

        # Generating the maze for each maze size but only once
        maze = visual_generate_maze(cols, rows, screen, clock)

        add_extra_paths(maze, cols, rows, extra_paths=10)

        # Saving maze information to a JSON file
        maze_info = [cell.to_dict() for cell in maze]

        maze_folder = os.path.join(experiments_folder, size)

        os.makedirs(maze_folder, exist_ok=True)

        maze_filename = os.path.join(maze_folder, f"{size}_maze.json")
        
        with open (maze_filename, "w") as f:
            json.dump(maze_info, f, indent=2)

        print(f"Saved {size} maze to {maze_filename}.")

        # Initialising enemies
        excluded_cells = {maze[0]} # Excluding the first cell
        enemy_cells = random_cell(maze, 3, excluded_cells) 

        enemy1 = Enemy(enemy_cells[0].x, enemy_cells[0].y, 'Graphics/Enemies/Enemy 1/Idle (36x30).png', algorithm = "UCS")
        enemy2 = Enemy(enemy_cells[1].x, enemy_cells[1].y, 'Graphics/Enemies/Enemy 2/Idle-Run (44x30).png', algorithm = "UCS")
        enemy3 = Enemy(enemy_cells[2].x, enemy_cells[2].y, 'Graphics/Enemies/Enemy 3/Idle (40x48).png', algorithm = "UCS")

        enemies = [enemy1, enemy2, enemy3]

        # Updating the cost of each cell
        for cell in maze:
            cell.set_cost(enemies, cols, rows)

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

        player = Player(start_cell.x, start_cell.y)
        algorithms = {
            "DFS": lambda grid, start, goal, cols, rows, corners=None: dfs_search(grid, start, goal),
            "BFS": lambda grid, start, goal, cols, rows, corners=None: bfs_search(grid, start, goal),
            "UCS": lambda grid, start, goal, cols, rows, corners=None: ucs_search(grid, start, goal),
            "A*_Manhattan": lambda grid, start, goal, cols, rows, corners: astar_corners_search(grid, start, corners, heuristic_manhattan),
            "A*_Euclidean": lambda grid, start, goal, cols, rows, corners: astar_corners_search(grid, start, corners, heuristic_euclidean)
        }
        
        for algo_name, algo_func in algorithms.items():
            print(f"Running {algo_name} experiments for {size} maze.")

            algo_results = []

            for run in range(1, 3):
                enemy_targets = [top_right, bottom_left, bottom_right]
                for enemy, target in zip(enemies, enemy_targets):
                    enemy.x = enemy.start_x
                    enemy.y = enemy.start_y
                    enemy.last_move_time = 0
                    enemy.calculate_path(maze, target)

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
                    player.path = path.copy()

                    animate_path(player, enemies, maze, screen, clock)

            overall_results[size][algo_name] = algo_results
            print(f"Completed {algo_name} experiments for {size} maze.")

        # Collecting items using A* and greedy search
        for algo_label, collect_func in [("A*_Items", astar_collect_items), ("Greedy_Items", greedy_collect_items)]:
            print(f"Running {algo_label} experiments for {size} maze.")

            items_algo_results = []

            for run in range(1, 2):

                # Resetting all the cells to their original state so they have their strawberry item
                for cell in maze:
                    cell.has_item = True

                # Restting the player to the start cell
                player.x =start_cell.x
                player.y = start_cell.y

                run_start = time.time()

                path = collect_func(maze, start_cell)

                run_elapsed = time.time() - run_start

                path_length = len(path) if path else None

                experiment_data = {"run": run, "time": run_elapsed, "path_length": path_length}

                experiment_filename = os.path.join(maze_folder, f"experiment_{algo_label}_{size}_{run}.json")

                with open(experiment_filename, "w") as f:
                    json.dump(experiment_data, f, indent=2)

                items_algo_results.append(experiment_data)

                if path:
                    player.path = path.copy()
                    animate_path(player, enemies, maze, screen, clock)

            overall_results[size][algo_label] = items_algo_results
            print(f"Completed {algo_label} experiments for {size} maze.")

        print(f"Running Reflex experiments for {size} maze.")

        for enemy in enemies:
            enemy.move_delay = 500

        # A GameState class which supports the Reflex Agent's decision making
        class GameState:
            def __init__(self, maze, player, enemies):
                self.maze = maze
                self.player = player
                self.enemies = enemies

            def getAgentPosition(self, index):
                return (self.player.x, self.player.y)

            def getLegalActions(self, agentIndex):
                actions = []

                x, y = self.player.x, self.player.y

                current_cell = get_cell(maze, x, y, cols, rows)

                if current_cell:
                    if not current_cell.walls["top"]:
                        actions.append("North")

                    if not current_cell.walls["bottom"]:
                        actions.append("South")

                    if not current_cell.walls["right"]:
                        actions.append("East")

                    if not current_cell.walls["left"]:
                        actions.append("West")

                # Do not reverse to the previous cell if there are alternatives
                if agentIndex == 0 and len(self.player.path) >= 2 and len(actions) > 1:
                    previous_cell = self.player.path[-2]
                    filtered_actions = []

                    for action in actions:
                        dx, dy = 0, 0
                        if action == "North":
                            dy = -1
                        elif action == "South":
                            dy = 1
                        elif action == "East":
                            dx = 1
                        elif action == "West":
                            dx = -1

                        new_x, new_y = x + dx, y + dy

                        # Skip the move if it would take us to the previous cell
                        if (new_x, new_y) == (previous_cell.x, previous_cell.y):
                            continue
                        filtered_actions.append(action)

                    if filtered_actions:
                        return filtered_actions

                return actions
            
            def generateSuccessor(self, index, action):
                new_player = Player(self.player.x, self.player.y)
                new_player.path = self.player.path.copy()

                new_state = GameState(self.maze, new_player, self.enemies)

                if action == "North":
                    new_player.move(0, -1, maze)

                elif action == "South":
                    new_player.move(0, 1, maze)

                elif action == "East":
                    new_player.move(1, 0, maze)

                elif action == "West":
                    new_player.move(-1, 0, maze)

                current_cell = get_cell(self.maze, new_player.x, new_player.y, cols, rows)
                
                """ if current_cell and current_cell.has_item:
                    current_cell.has_item = False """

                return new_state

            def getAllCells(self):
                return [(cell.x, cell.y) for cell in maze]
            
            def getOpponentPositions(self):
                return [(enemy.x, enemy.y) for enemy in self.enemies]
            
        reflex_results = []

        # Maze skip timeout setting based on maze size and how many opponents there are
        size_timeouts = {
            "small": {1: 60, 2: 90, 3: 120},
            "medium": {1: 60, 2: 90, 3: 120},
            "large": {1: 60, 2: 90, 3: 120}
        }
        
        # Determining maze size category
        if cols <= 10 and rows <= 10:
            size = "small"
        elif cols <= 17 and rows <= 17:
            size = "medium"
        else:
            size = "large"
        
        timeout = 90

        # Until every cell's item is collected
        for run in range(1, 2):

            
            
            # Resetting the player position
            player.x = start_cell.x
            player.y = start_cell.y

            # Resetting the item on the maze
            for cell in maze:
                cell.has_item = True

            # New ReflexAgent
            reflex_agent = ReflexAgent()
            reflex_agent.visited = set()

            current_cell = get_cell(maze, player.x, player.y, cols, rows)

            # Collecting the starting cell's item
            if current_cell:
                current_cell.has_item = False

            # Recording the path taken by the reflex agent
            reflex_path = [current_cell]

            max_steps = cols * rows * 8 # Preventing infinite loop
            steps = 0
            run_start = time.time()

            # Until all the items are collected
            while any(cell.has_item for cell in maze):
                if time.time() - run_start > timeout:
                    print(f"Run {run} exceeded {timeout}s timeout.")
                    break
                # Having a counter for remaining items - the reflex agent doesn't know when to stop its implementation
                # remaining_items = sum(1 for cell in maze if cell.has_item)

                # if remaining_items == 0:
                #     break

                state = GameState(maze, player, enemies)

                action = reflex_agent.getAction(state)

                if action == "Stop":
                    break

                elif action == "South":
                    player.move(0, 1, maze)

                elif action == "North":
                    player.move(0, -1, maze)

                elif action == "East":
                    player.move(1, 0, maze)

                elif action == "West":
                    player.move(-1, 0, maze)

                # Marking the cell as visited
                current_cell = get_cell(maze, player.x, player.y, cols, rows)

                if current_cell and current_cell.has_item:
                    current_cell.has_item = False
                    #remaining_items -= 1

                reflex_path.append(current_cell)

                steps += 1

                for enemy in enemies:
                    enemy.calculate_random_move(maze)
                    enemy.move(maze)
                    
                # Visualising each step.
                screen.fill(pygame.Color("darkslategray"))

                for cell in maze:
                    cell.draw(screen)
                    if cell.has_item:
                        cell.draw_item(screen, strawberry_img)

                current_cell = get_cell(maze, player.x, player.y, cols, rows)

                if current_cell:
                    current_cell.highlight(screen, pygame.Color("coral"))

                player.draw(screen)

                for enemy in enemies:
                    enemy.draw(screen)

                animate_path(player, enemies, maze, screen, clock)

                pygame.display.update()

                clock.tick(60)

            # Setting and animating the player's path
            player.path = reflex_path.copy()
                
            run_elapsed = time.time() - run_start

            experiment_data = {"run": run, "time": run_elapsed, "path_length": len(reflex_path)}
            experiment_filename = os.path.join(maze_folder, f"experiment_Reflex_{size}_{run}.json")
            
            with open(experiment_filename, "w") as f:
                json.dump(experiment_data, f, indent=2)
            
            reflex_results.append(experiment_data)

        overall_results[size]["Reflex"] = reflex_results

        print(f"Completed Reflex experiments for {size} maze.")

        # Minmax for one opponent
        print(f"Running Minmax experiments for {size} maze with 1 opponent.")
        
        minmax_results_1 = run_minmax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 1, clock, screen)
        overall_results[size]["Minmax_1_Opp"] = minmax_results_1

        # Minmax for two opponents
        print(f"Running Minmax experiments for {size} maze with 2 opponents.")
        
        minmax_results_2 = run_minmax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 2, clock, screen)
        overall_results[size]["Minmax_2_Opp"] = minmax_results_2

        # Minmax for three opponents
        print(f"Running Minmax experiments for {size} maze with 3 opponents.")
        
        minmax_results_3 = run_minmax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 3, clock, screen)
        overall_results[size]["Minmax_3_Opp"] = minmax_results_3

        # Alpha-beta for one opponent
        print(f"Running Alpha-Beta experiments for {size} maze with 1 opponent.")
        
        alphaBeta_results_1 = run_alphabeta_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 1, clock, screen)
        overall_results[size]["Alpha-Beta_1_Opp"] = alphaBeta_results_1

        # Alpha-beta for two opponents
        print(f"Running Alpha-Beta experiments for {size} maze with 2 opponents.")
        
        alphaBeta_results_2 = run_alphabeta_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 2, clock, screen)
        overall_results[size]["Alpha-Beta_2_Opp"] = alphaBeta_results_2

        # Alpha-beta for three opponents
        print(f"Running Alpha-Beta experiments for {size} maze with 3 opponents.")
        
        alphaBeta_results_3 = run_alphabeta_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 3, clock, screen)
        overall_results[size]["Alpha-Beta_3_Opp"] = alphaBeta_results_3

        print(f"Running Expectimax experiments for {size} maze with 1 opponent.")

        expectimax_results_1 = run_expectimax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 1, clock, screen)
        overall_results[size]["Expectimax_1_Opp"] = expectimax_results_1

        print(f"Running Expectimax experiments for {size} maze with 2 opponents.")

        expectimax_results_2 = run_expectimax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 2, clock, screen)
        overall_results[size]["Expectimax_2_Opp"] = expectimax_results_2

        print(f"Running Expectimax experiments for {size} maze with 3 opponents.")

        expectimax_results_3 = run_expectimax_experiments(maze, maze_folder, cols, rows, start_cell, top_left, goal_cell, enemies, 3, clock, screen)
        overall_results[size]["Expectimax_3_Opp"] = expectimax_results_3

        # Saving each experiment result as a JSON file
        results_filename = os.path.join(experiments_folder, f"results_{size}.json")
            
        with open(results_filename, "w") as f:
            json.dump(overall_results[size], f, indent = 2)

        print(f"Saved overall results for the {size} maze in {results_filename}.")

        # Pausing before moving to the next maze size
        pygame.time.delay(0)

    print("All experiments have been completed.")

# Generation of graphs bby reading JSON files and compiling the results

# Setting the plotting style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def load_experiment_data(experiments_dir="experiments"):
    data = []
    valid_sizes = ['small', 'medium', 'large']

    # Going through each maze size directory
    for maze_size in valid_sizes:
        maze_dir = os.path.join(experiments_dir, maze_size)
        if not os.path.isdir(maze_dir):
            continue

    # Processing each JSON file in the maze directory
    for filename in os.listdir(maze_dir):
        if filename.endswith(".json") and filename.startswith("experiment_"):

            filepath = os.path.join(maze_dir, filename)

            # Extracting algorithm info from filename
            parts = filename.split('_')
            algo_key = parts[1]
            opp_param = parts[2] if len(parts) > 3 else "0"

            with open(filepath, 'r') as f:
                exp_data = json.load(f)

                if isinstance(exp_data, list):

                    for run in exp_data:

                        run['maze_size'] = maze_size
                        run['algorithm'] = algo_key
                        run['opponents'] = opp_param

                        data.append(run)
                else:

                    exp_data['maze_size'] = maze_size
                    exp_data['algorithm'] = algo_key
                    exp_data['opponents'] = opp_param

                    data.append(exp_data)

    for result_file in ['results_small.json', 'results_medium.json', 'results_large.json']:
        
        result_path = os.path.join(experiments_dir, result_file)
        
        if os.path.exists(result_path):
            
            with open(result_path, 'r') as f:
                result_data = json.load(f)
                
                # Adding results to data list
                if isinstance(result_data, dict):
                    
                    for algo, runs in result_data.items():
                        
                        for run in runs:
                            run['algorithm'] = algo
                            run['maze_size'] = result_file.split('_')[-1].split('.')[0]
                            
                            data.append(run)

    return pd.DataFrame(data)

def plot_early_deliverables(df):

    # Filtering for the early algorithms
    early_algs = ['DFS', 'BFS', 'UCS']
    df_early = df[df['algorithm'].isin(early_algs)]
    
    # Plotting the time comparison
    plt.figure()

    sns.barplot(data=df_early, x='maze_size', y='time', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("Early Deliverables: Average Time per Maze Size")
    plt.ylabel("Time (seconds)")
    
    plt.savefig("appendix_figures/early_time_comparison.png", bbox_inches='tight')
    plt.close()
    
    # Plotting the path length comparison
    plt.figure()
    
    sns.barplot(data=df_early, x='maze_size', y='path_length', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("Early Deliverables: Average Path Length per Maze Size")
    plt.ylabel("Path Length")
    
    plt.savefig("appendix_figures/early_path_comparison.png", bbox_inches='tight')
    plt.close()

def plot_astar_heuristics(df):
    # Filtering for A* variants
    df_astar = df[df['algorithm'].isin(['A*_Manhattan', 'A*_Euclidean'])]
    
    # Time comparison
    plt.figure()
    
    sns.barplot(data=df_astar, x='maze_size', y='time', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("A* Heuristics: Time Comparison")
    plt.ylabel("Time (seconds)")
    
    plt.savefig("appendix_figures/astar_heuristics_time.png", bbox_inches='tight')
    plt.close()
    
    # Path length comparison
    plt.figure()
    sns.barplot(data=df_astar, x='maze_size', y='path_length', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("A* Heuristics: Path Length Comparison")
    plt.ylabel("Path Length")
    
    plt.savefig("appendix_figures/astar_heuristics_path.png", bbox_inches='tight')
    plt.close()

def plot_items_collection(df):
    # Filtering for item collection algorithms
    df_items = df[df['algorithm'].isin(['A*_Items', 'Greedy_Items'])]
    
    # Time comparison
    plt.figure()
    sns.barplot(data=df_items, x='maze_size', y='time', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("Item Collection: Time Comparison")
    plt.ylabel("Time (seconds)")
    
    plt.savefig("appendix_figures/items_time_comparison.png", bbox_inches='tight')
    plt.close()
    
    # Path length comparison
    plt.figure()
    sns.barplot(data=df_items, x='maze_size', y='path_length', hue='algorithm', order=['small', 'medium', 'large'])
    
    plt.title("Item Collection: Path Length Comparison")
    plt.ylabel("Path Length")
    
    plt.savefig("appendix_figures/items_path_comparison.png", bbox_inches='tight')
    plt.close()

def plot_adversarial_comparison(df):
    # Filtering adversarial algorithms
    adversaries = ['Minmax', 'Alpha-Beta', 'Expectimax']
    df_adv = df[df['algorithm'].isin(adversaries)]
    
    # Grouping by opponents and algorithm
    g = sns.catplot(
        data=df_adv, kind='bar',
        
        x='opponents', y='time', hue='algorithm',
        
        col='maze_size', col_order=['small', 'medium', 'large'],
        
        errorbar='sd', palette='dark', alpha=0.6
    )

    g.set_axis_labels("Number of Opponents", "Time (seconds)")
    
    g.set_titles("Maze Size: {col_name}")
    
    g.fig.suptitle("Adversarial Algorithms: Time by Opponents and Maze Size", y=1.05)
    
    plt.savefig("appendix_figures/adversarial_time_comparison.png", bbox_inches='tight')
    plt.close()

def plot_overall_summary(df):
    # Aggregating mean time and path length per algorithm
    df_summary = df.groupby(['algorithm', 'maze_size']).agg({'time': 'mean', 'path_length': 'mean'}).reset_index()
    
    # Time summary
    plt.figure()
    sns.lineplot(data=df_summary, x='maze_size', y='time', hue='algorithm', marker='o', sort=False, markersize=10)
    
    plt.title("Algorithm Time Comparison Across Maze Sizes")
    plt.ylabel("Average Time (seconds)")
    
    plt.savefig("appendix_figures/summary_time.png", bbox_inches='tight')
    plt.close()
    
    # Path length summary
    plt.figure()
    sns.lineplot(data=df_summary, x='maze_size', y='path_length', hue='algorithm', marker='o', sort=False, markersize=10)
    
    plt.title("Algorithm Path Length Comparison Across Maze Sizes")
    plt.ylabel("Average Path Length")
    
    plt.savefig("appendix_figures/summary_path.png", bbox_inches='tight')
    plt.close()

def main():
    run_experiments()

    # Creating the output directory
    os.makedirs("appendix_figures", exist_ok=True)
    
    # Loading and preprocessing data
    df = load_experiment_data()
    
    # Generating plots
    plot_early_deliverables(df)
    plot_astar_heuristics(df)
    plot_items_collection(df)
    plot_adversarial_comparison(df)
    plot_overall_summary(df)

    pygame.quit()

if __name__ == "__main__":
    main()