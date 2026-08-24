# agent.py
import random
from collections import deque
import heapq
import math

class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # If standing directly on food, or just wander / move towards coordinates
        pos = percept.get('agent_pos')
        # Simple heuristic or fallback random sweep
        return random.choice(self.actions_pool)


class SimpleReflexAgent:
    """A simple reflex agent that acts only on current percepts using IF-THEN rules."""

    def sense_and_act(self, percept: dict) -> str:
        # Rule 1: If food is here, collect it
        if percept.get('food_here'):
            return 'Suck'   # You can treat 'Suck' as a placeholder action

        # Rule 2: If wall ahead, turn left
        elif percept.get('wall_ahead'):
            return 'Left'

        # Rule 3: If toxin here, move away (basic avoidance)
        elif percept.get('toxin_here'):
            return 'Right'

        # Rule 4: Default action: move forward
        else:
            return 'Up'



'''
class ModelBasedAgent:
    def __init__(self):
        self.visited_cells = set()
        self.last_action = None

    def sense_and_act(self, percept: dict, agent_pos: tuple) -> str:
        # Update memory: mark current cell as visited
        self.visited_cells.add(agent_pos)

        # Rule 1: If food is here, collect
        if percept.get('food_here'):
            self.last_action = 'Suck'
            return 'Suck'

        # Rule 2: If there is a wall ahead, try to turn left or right (prefer a move that doesn't head back)
        elif percept.get('wall_ahead') and (agent_pos[0]-1, agent_pos[1]) in self.visited_cells:
            self.last_action = 'Right'
            return 'Right'

        elif percept.get('wall_ahead'):
            left_cell = (agent_pos[0]-1, agent_pos[1])
            right_cell = (agent_pos[0]+1, agent_pos[1])

            # 1. If left was visited, prefer turning right to explore new ground
            if left_cell in self.visited_cells and right_cell not in self.visited_cells:
                action = 'Right'
            # 2. If right was visited, prefer turning left to explore new ground
            elif right_cell in self.visited_cells and left_cell not in self.visited_cells:
                action = 'Left'
            # Fallback: If neither are visited, default to a turn
            else: 
                action = 'Left'

            self.last_action = action
            return action

        # RUle 3: If there is a toxin ahead, move away (basic avoidance)
        elif percept.get('toxin_here'):
            self.last_action = 'Right'
            return 'Right'

        # Rule 4: If opponent here, move away
        elif percept.get('opponent_here'):
            self.last_action = 'Down'
            return 'Down'

        # Rule 5: Default move forward 
        else:
            self.last_action = 'Up'
            return 'Up'  
'''


class ModelBasedAgent:
    def __init__(self, width=12, height=12):
        self.visited_cells = set()
        self.last_action = None
        self.width = width
        self.height = height

    def sense_and_act(self, percept: dict, agent_pos: tuple) -> str:
        # 1. Update Memory State
        self.visited_cells.add(agent_pos)

        # Rule 1: If standing on food, collect it
        if percept.get('food_here'):
            self.last_action = 'Suck'
            return 'Suck'

        # 2. Compute Absolute Grid Coordinates of 4 Neighbors
        x, y = agent_pos
        up_cell    = (x, y + 1)
        down_cell  = (x, y - 1)
        left_cell  = (x - 1, y)
        right_cell = (x + 1, y)

        # Validity checks including grid boundaries and walls
        is_left_valid  = (x - 1 >= 0) and not percept.get('wall_left')
        is_right_valid = (x + 1 < self.width) and not percept.get('wall_right')
        is_up_valid    = (y + 1 < self.height) and not percept.get('wall_up')
        is_down_valid  = (y - 1 >= 0) and not percept.get('wall_down')

        # 3. Collect all valid unvisited moves
        unvisited_moves = []
        if is_left_valid and left_cell not in self.visited_cells:
            unvisited_moves.append('Left')
        if is_right_valid and right_cell not in self.visited_cells:
            unvisited_moves.append('Right')
        if is_up_valid and up_cell not in self.visited_cells:
            unvisited_moves.append('Up')
        if is_down_valid and down_cell not in self.visited_cells:
            unvisited_moves.append('Down')

        if unvisited_moves:
            action = random.choice(unvisited_moves)
        else:
            # Fallback: If all surrounding valid cells have been visited, pick randomly from any valid direction
            valid_moves = []
            if is_left_valid:  valid_moves.append('Left')
            if is_right_valid: valid_moves.append('Right')
            if is_up_valid:    valid_moves.append('Up')
            if is_down_valid:  valid_moves.append('Down')

            action = random.choice(valid_moves) if valid_moves else 'Up'

        self.last_action = action
        return action

        
        
# Goal-based agent         
class SearchAgent:

    def __init__(self):
        # Stores the sequence of actions that the agent plans to execute
        self.plan = []

        # Change this to 'BFS', 'DFS', or 'UCS' to compare algorithms
        self.active_algo = 'AStar'
        
    def manhattan_distance(self, pos, goal):
       
        # Calculate Manhattan Distance between two grid positions.
        

        x1, y1 = pos
        x2, y2 = goal

        return abs(x1 - x2) + abs(y1 - y2)  
    
    def euclidean_distance(self, pos, goal):
        """
        Calculate straight-line distance between two grid positions.
        """

        x1, y1 = pos
        x2, y2 = goal

        return math.sqrt(
            (x1 - x2) ** 2 +
            (y1 - y2) ** 2
        )
          


    def _get_neighbors(self, position, walls, grid_size):
        """
        Return all valid neighboring cells that the agent can move to.
        """

        x, y = position
        width, height = grid_size

        # Possible actions and the coordinate produced by each action
        candidates = [
            ('Up', (x, y + 1)),
            ('Down', (x, y - 1)),
            ('Left', (x - 1, y)),
            ('Right', (x + 1, y))
        ]

        valid_neighbors = []

        # Converting to set makes wall lookup efficient
        wall_set = set(walls)

        for action, next_position in candidates:
            nx, ny = next_position

            # Make sure the new coordinate stays inside the grid
            inside_grid = (
                0 <= nx < width and
                0 <= ny < height
            )

            # Make sure the new coordinate is not a wall
            not_a_wall = next_position not in wall_set

            if inside_grid and not_a_wall:
                valid_neighbors.append((action, next_position))

        return valid_neighbors


    # BREADTH-FIRST SEARCH

    def bfs_search(self, start, goal, walls, grid_size):
        """
        BFS uses a FIFO queue and finds the shortest path
        when every movement has the same cost.
        """

        # Already at the goal
        if start == goal:
            return []

        # Each frontier item contains:
        # (current_position, actions_taken_to_reach_it)
        frontier = deque([
            (start, [])
        ])

        # Prevent visiting the same state repeatedly
        reached = {start}

        while frontier:

            # FIFO: remove the oldest item
            current_position, path = frontier.popleft()

            # Expand all valid neighboring cells
            for action, next_position in self._get_neighbors(
                    current_position,
                    walls,
                    grid_size):

                # Skip states we already discovered
                if next_position in reached:
                    continue

                # Path required to reach this neighbor
                new_path = path + [action]

                # Goal test
                if next_position == goal:
                    return new_path

                # Mark it before adding it to the frontier
                reached.add(next_position)

                # Add new state to back of FIFO queue
                frontier.append(
                    (next_position, new_path)
                )

        # No route exists
        return None


    # DEPTH-FIRST SEARCH

    def dfs_search(self, start, goal, walls, grid_size):
        """
        DFS uses a LIFO stack.
        It explores one path deeply before trying alternatives.
        """

        if start == goal:
            return []

        # Python list is used as a stack
        frontier = [
            (start, [])
        ]

        reached = {start}

        while frontier:

            # LIFO: remove the most recently added node
            current_position, path = frontier.pop()

            for action, next_position in self._get_neighbors(
                    current_position,
                    walls,
                    grid_size):

                if next_position in reached:
                    continue

                new_path = path + [action]

                if next_position == goal:
                    return new_path

                reached.add(next_position)

                # Add to top of stack
                frontier.append(
                    (next_position, new_path)
                )

        return None


    # UNIFORM-COST SEARCH

    def ucs_search(self, start, goal, walls, grid_size):
        """
        UCS explores the path with the lowest total path cost g(n).
        Each movement in this grid costs 1.
        """

        if start == goal:
            return []

        # Priority queue item:
        # (total_cost, current_position, path)
        frontier = [
            (0, start, [])
        ]

        # Store the cheapest known cost for each reached state
        reached = {
            start: 0
        }

        while frontier:

            # Remove the path with the lowest total cost
            current_cost, current_position, path = heapq.heappop(frontier)

            # Goal test
            if current_position == goal:
                return path

            # Ignore an outdated, more expensive path
            if current_cost > reached.get(current_position, float('inf')):
                continue

            for action, next_position in self._get_neighbors(
                    current_position,
                    walls,
                    grid_size):

                # Every grid movement costs 1
                new_cost = current_cost + 1

                # Visit if this is a new state or a cheaper path
                if (
                    next_position not in reached
                    or new_cost < reached[next_position]
                ):
                    reached[next_position] = new_cost

                    new_path = path + [action]

                    heapq.heappush(
                        frontier,
                        (new_cost, next_position, new_path)
                    )

        return None
    
    
    def astar_search(
            self,
            start_pos,
            goal_pos,
            walls,
            grid_size,
            heuristic_type='manhattan'):
        """
        A* Search uses:

            f(n) = g(n) + h(n)

        g(n) = actual path cost so far
        h(n) = estimated cost to the goal
        """

        # If we are already at the goal, no actions are required
        if start_pos == goal_pos:
            return []


        # Choose which heuristic A* should use


        if heuristic_type == 'manhattan':
            heuristic = self.manhattan_distance

        elif heuristic_type == 'euclidean':
            heuristic = self.euclidean_distance

        else:
            raise ValueError(
                f"Unknown heuristic type: {heuristic_type}"
            )

        # ---------------------------------------------------------
        # Create the priority queue
        #
        # Each item:
        # (f_cost, g_cost, current_position, path_taken)
        # ---------------------------------------------------------

        frontier = []

        # Starting node:
        # g(n) = 0
        # h(n) = heuristic from start to goal
        # f(n) = g(n) + h(n)

        g_start = 0
        h_start = heuristic(start_pos, goal_pos)
        f_start = g_start + h_start

        heapq.heappush(
            frontier,
            (f_start, g_start, start_pos, [])
        )

        # Stores states already explored
        reached_states = set()

        # A* main loop

        while frontier:

            # Get the node with the smallest f(n)
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(
                frontier
            )

            # Skip if this state has already been processed
            if current_pos in reached_states:
                continue

            # Goal test
            if current_pos == goal_pos:
                return path_taken

            # Mark this state as explored
            reached_states.add(current_pos)

            # -----------------------------------------------------
            # Expand neighboring states
            # -----------------------------------------------------

            for action, next_pos in self._get_neighbors(
                    current_pos,
                    walls,
                    grid_size):

                # Ignore already explored states
                if next_pos in reached_states:
                    continue

                # Each movement costs 1
                g_new = g_cost + 1

                # Estimate remaining distance
                h_new = heuristic(
                    next_pos,
                    goal_pos
                )

                # A* evaluation function
                f_new = g_new + h_new

                # Add this action to the path
                new_path = path_taken + [action]

                # Add neighbor to priority queue
                heapq.heappush(
                    frontier,
                    (
                        f_new,
                        g_new,
                        next_pos,
                        new_path
                    )
                )

        # No path exists
        return None
    
    

    # PLANNING + ACTION EXECUTION

    def sense_and_act(self, percept: dict, agent_pos: tuple) -> str:
        """
        Create a plan when there is no existing plan.
        Then execute that plan one action at a time.
        """

        # Only calculate a new route when the previous plan is finished
        if not self.plan:

            food_positions = percept.get('all_food', [])

            # Normally the environment stops before this happens
            if not food_positions:
                return 'Up'


            # Choose the closest food using Manhattan distance

            target = min(
                food_positions,
                key=lambda food:
                    abs(food[0] - agent_pos[0])
                    + abs(food[1] - agent_pos[1])
            )

            walls = percept.get('walls', [])
            grid_size = percept.get('grid_size')


            # Generate the plan using the selected algorithm

            if self.active_algo == 'BFS':

                self.plan = self.bfs_search(
                    agent_pos,
                    target,
                    walls,
                    grid_size
                ) or []

            elif self.active_algo == 'DFS':

                self.plan = self.dfs_search(
                    agent_pos,
                    target,
                    walls,
                    grid_size
                ) or []

            elif self.active_algo == 'UCS':

                self.plan = self.ucs_search(
                    agent_pos,
                    target,
                    walls,
                    grid_size
                ) or []
                
            elif self.active_algo == 'AStar':

                self.plan = self.astar_search(
                    agent_pos,
                    target,
                    walls,
                    grid_size,
                    heuristic_type='manhattan'
                ) or []

            else:
                raise ValueError(
                    f"Unknown search algorithm: {self.active_algo}"
                )

        # Execute only the first action of the existing plan
        if self.plan:
            return self.plan.pop(0)

        # Fallback if no route exists
        return 'Up' 
    
    
    