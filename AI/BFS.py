"""
This program has built upon the base C++ island-counting algorithm (BFS EG2) to a complete maze-solving application. 
I had already learned BFS in my previous classes, and I have recently modified it and developed it to solve 
the shortest path problem by implementing several key improvements: 
(1) Dynamics for text file I/O to work on any maze size up to 50x50; 
(2) Moving from 8-direction to 4-direction movement because mazes limit diagonal travel only to horizontal and 
vertical steps;
(3) Moving from boolean visit tracking to integer distance matrices, which enable me to count precise steps from 
start {0,0} to finish {rows-1,cols-1}; 
(4) Using the parent pointer dictionaries to build the real solution path for visualization; 
(5) Developing an interactive menu system that allows me to select from pre-set examples or custom files. 

Python builds collections for the algorithm to use. O(1) queue operation deque, essential for efficient BFS. 
Unlike the prior island counter, where the only thing it actually does is mark cells visited (True/False), 
this is just exactly the distance (integer) from the starting position. Here is where the BFS level-order property 
kicks in: the distance will be guaranteed the first time we are dequeueing the finish cell to be the shortest path 
for use at a later time (using parent pointers stored in the trail) or to walk backward from finish to start using 
the traverse, marking the path with asterisks for optional visualization. This illustrates my shift from less complicated 
connectivity checking to path optimization preserving the same O(rows×cols) time complexity.
"""

from collections import deque

def read_maze(filename):
    """
    Name: read_maze
    Function description: Opens the maze text file and converts it into a 
                       workable grid format that my program can understand.
                       Enforces maximum size of 50x50 for proper display.
    Inputs: 
        - filename: string containing the name of the text file (e.g., "MazeEg1.txt")
    Outputs: 
        - Returns three things in a tuple: (maze_grid, row_count, col_count)
        - If something goes wrong (file not found, empty file, blocked start/finish, 
          or size > 50), returns (None, 0, 0)
    Function process: I open the file safely using 'with' statement, read each 
                      line stripping away empty spaces and newlines, convert 
                      each character from text '0'/'1' to integers 0/1, and 
                      build a 2D list. I check that rows and cols are not 
                      greater than 50. I then check that the start position 
                      {0,0} and finish position {last_row,last_col} aren't walls.
    """
    try:
        with open(filename, 'r') as file:
            # Read all non-empty lines, stripping whitespace
            lines = [line.strip() for line in file if line.strip()]
        
        if not lines:
            print("Error: The file appears to be empty")
            return None, 0, 0
        
        # Check row count immediately
        if len(lines) > 50:
            print(f"Error: Maze has {len(lines)} rows. Maximum allowed is 50.")
            print("Please use a smaller maze (50x50 or less)")
            return None, 0, 0
        
        # Convert each line from string of digits to list of integers
        maze = []
        cols = 0
        for line in lines:
            # Check column count
            if len(line) > 50:
                print(f"Error: Maze has {len(line)} columns. Maximum allowed is 50.")
                print("Please use a smaller maze (50x50 or less)")
                return None, 0, 0
            
            if cols == 0:
                cols = len(line)
            
            row = [int(char) for char in line]
            maze.append(row)
        
        rows = len(maze)
        
        # Final size validation
        if rows > 50 or cols > 50:
            print(f"Error: Maze size {rows}x{cols} exceeds maximum 50x50.")
            return None, 0, 0
        
        # Safety check: Make sure we can actually start and finish
        if maze[0][0] == 1:
            print("Error: Start position {0,0} is blocked by a wall")
            return None, 0, 0
            
        if maze[rows-1][cols-1] == 1:
            print(f"Error: Finish position {{{rows-1},{cols-1}}} is blocked by a wall")
            return None, 0, 0
            
        return maze, rows, cols
        
    except FileNotFoundError:
        print(f"Error: Could not find the file '{filename}'")
        return None, 0, 0


def SolveMaze(maze, rows, cols):
    """
    Name: SolveMaze
    Function description: This is the brain of my program - it uses the BFS 
                          algorithm to find the shortest path from Start to Finish.
    Inputs: 
        - maze: The 2D grid containing 0s (paths) and 1s (walls)
        - rows: How many rows the maze has (max 50)
        - cols: How many columns the maze has (max 50)
    Outputs: 
        - Returns a tuple: (shortest_distance, parent_dictionary)
        - shortest_distance is the number of steps (integer), or -1 if impossible
        - parent_dictionary keeps track of how we got to each cell (for visualization)
    Function process: I create a distance grid initialized to -1 (meaning 
                      "haven't visited yet"). I use a deque as my queue, starting 
                      with position {0,0} at distance 0. Then I enter my main loop: 
                      dequeue the front cell, check if it's the finish, and if not, 
                      check all 4 neighbors (up/down/left/right). For each valid 
                      neighbor that's a path (0) and unvisited (-1), I record its 
                      distance (parent distance + 1), store where it came from in 
                      my parents dictionary, and enqueue it. The moment I dequeue 
                      the finish cell, I return its distance - this is guaranteed 
                      to be shortest because of BFS properties.
    """
    # These are my direction vectors - I use them to check up, down, left, right
    # I learned that for mazes, we only need 4 directions, not 8 like in island counting
    d_row = [-1, 1, 0, 0]  # Up, Down, No-change, No-change
    d_col = [0, 0, -1, 1]  # No-change, No-change, Left, Right
    
    # Initialize distance matrix to -1 (unvisited)
    # I use -1 instead of False because I need to store the actual step count
    dist = [[-1 for _ in range(cols)] for _ in range(rows)]
    
    # Dictionary to remember where we came from: {(row, col): (parent_row, parent_col)}
    # This is how I'll reconstruct the path later for visualization
    parents = {}
    
    # Set up my queue with the starting position
    queue = deque()
    queue.append((0, 0))
    dist[0][0] = 0  # Start is 0 steps away from itself
    
    end_row, end_col = rows - 1, cols - 1
    
    # Main BFS loop - keep going while there are cells to explore
    while queue:
        r, c = queue.popleft()  # Get the next cell from front of line
        
        # Check if I reached the finish!
        if r == end_row and c == end_col:
            return dist[r][c], parents
        
        # Check all 4 possible directions I can move
        for k in range(4):
            new_row = r + d_row[k]
            new_col = c + d_col[k]
            
            # Make sure the new position is actually inside the maze boundaries
            if 0 <= new_row < rows and 0 <= new_col < cols:
                # Check two things: is it a path (0)? and have I not visited it yet (-1)?
                if maze[new_row][new_col] == 0 and dist[new_row][new_col] == -1:
                    # Record the distance - it's one more than where we came from
                    dist[new_row][new_col] = dist[r][c] + 1
                    # Remember that we got here from (r, c) - this is for the path drawing
                    parents[(new_row, new_col)] = (r, c)
                    # Add to queue to explore from here later
                    queue.append((new_row, new_col))
    
    # If I get here, the queue is empty but I never found the finish - no path exists
    return -1, parents


def show_visual_solution(maze, rows, cols, parents):
    """
    Name: show_visual_solution
    Function description: This creates a pretty picture showing the actual route 
                          taken from Start to Finish using the parent pointers.
    Inputs: 
        - maze: The original maze grid
        - rows, cols: Dimensions of the maze (max 50 for proper display)
        - parents: The dictionary I built during BFS that tells me how to get back
    Outputs: None (just prints to screen)
    Function process: I create a fresh display grid where I replace 0s with dots 
                      and 1s with hash symbols for clarity. I mark S and F. Then 
                      I start at the finish and follow the breadcrumbs backward 
                      through the parents dictionary until I reach the start, 
                      marking each step with an asterisk (*). Finally I print it.
    """
    
    # Build the display grid - convert numbers to symbols
    display = []
    for i in range(rows):
        row = []
        for j in range(cols):
            if maze[i][j] == 1:
                row.append('#')  # Wall
            else:
                row.append('.')  # Open space
        display.append(row)
    
    # Mark the special positions
    display[0][0] = 'S'  # Start is always top-left
    display[rows-1][cols-1] = 'F'  # Finish is always bottom-right
    
    # Now I walk backwards from F to S using the parent breadcrumbs
    r, c = rows - 1, cols - 1
    
    while (r, c) != (0, 0):
        # Look up who my parent is (where I came from to get here)
        if (r, c) in parents:
            parent_r, parent_c = parents[(r, c)]
            
            # Don't overwrite the F symbol, but mark everything else with *
            if not (r == rows - 1 and c == cols - 1):
                display[r][c] = '*'
            
            # Move to the parent position and continue
            r, c = parent_r, parent_c
        else:
            break  # Safety check - shouldn't happen if path exists
    
    # Print the final pretty picture
    print("\nVisual Solution:")
    print("Legend: S=Start, F=Finish, *=Path Taken, #=Wall, .=Open Space")
    print()
    for row in display:
        print(' '.join(row))


def main():
    """
    This is where my program starts. I give the user a menu to choose which 
    maze they want to solve. Maximum size is 50x50.
    """
    print("=== BFS Maze Solver (Max 50x50) ===")
    print("Select which maze to solve:")
    print("1. MazeEg1.txt")
    print("2. MazeEg2.txt")  
    print("3. Custom file")
    
    # Get user's choice safely
    try:
        choice = int(input("\nEnter your choice (1-3): "))
    except ValueError:
        choice = 1
    
    # Determine which file to open based on choice
    if choice == 1:
        filename = "MazeEg1.txt"
    elif choice == 2:
        filename = "MazeEg2.txt"
    else:
        filename = input("Enter your maze filename (eg. abab.txt): ")
    
    # Step 1: Read the file (with 50x50 limit)
    maze, rows, cols = read_maze(filename)
    if maze is None:
        return
    
    print(f"\nDimensions: {rows} x {cols}")
    print(f"Start: {{0,0}}, Finish: {{{rows-1},{cols-1}}}")
    
    # Step 2: Solve it using my BFS algorithm
    distance, parents = SolveMaze(maze, rows, cols)
    
    # Step 3: Show results
    if distance == -1:
        print("No path exists.")
    else:
        print(f"Shortest distance: {distance}")
        
        ans = input("\nShow path? (y/n): ")
        if ans.lower() == 'y':
            show_visual_solution(maze, rows, cols, parents)


if __name__ == "__main__":
    main()
