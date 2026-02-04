import heapq
import time
import json

def solve_CSP(input):
    """
    Solves the square packing constraint satisfaction problem (CSP).

    -------------------
    Input dictionary:
    -------------------
    The function accepts a dictionary `input` with the following format
    {
        'rows'           : int,     # Number of rows in the board
        'cols'           : int,     # Number of columns in the board
        'square_count'   : int,     # Total number of squares to place
        'max_square_size': int,     # Maximum size of square (side length)
        'obstacles'      : List[Tuple[int, int]]  # Grid positions blocked (0-indexed)
    }

    ----------------------
    Output list format:
    ----------------------
    The return value is a list of placed square descriptors:

        List[Tuple[int, int, int]]

    Each tuple `(size, row, col)` means a square of side `size` is placed with its top-left
    corner at `(row, col)`, using 0-based indexing.

    Example output:
        [(2,0,0), (1,0,2), (4,0,3), (1,0,7), (1,1,7), (1,2,0), (2,2,1), (1,2,7)]

    This means:
        - A 2x2 square at row 0, col 0
        - A 1x1 square at row 0, col 2
        - A 4x4 square at row 0, col 3
        - etc.
    """
    rows = input["rows"]
    cols = input["cols"]
    square_count = input["square_count"]
    max_square_size = input["max_square_size"]
    obstacles = set(tuple(obstacle) for obstacle in input["obstacles"])

    assignment = []
    occupied = set()
    domain = generateDomains(rows, cols, max_square_size, obstacles)
    result = backtrack(rows, cols, square_count, domain, max_square_size, obstacles, assignment, occupied)
    return result


def generateDomains(rows, cols, max_square_size, obstacles):
    domain = set()
    for row in range(rows):
        for col in range(cols):
            max_size = min(rows-row, cols-col)
            max_size = min(max_size, max_square_size)
            for square_size in range(1, max_size+1):
                # check whether the square (square_size, row, col) contains obstacles
                isValid = True
                for i in range(row, row+square_size):
                    if (i, col+square_size-1) in obstacles:
                        isValid = False
                        break
                if isValid:
                    for j in range(col, col+square_size):
                        if (row+square_size-1, j) in obstacles:
                            isValid = False
                            break
                if not isValid:
                    break
                else:
                    domain.add((square_size, row, col))
    # domains = [domain.copy() for i in range(square_count)]
    return domain


def backtrack(rows, cols, square_count, domain, max_square_size, obstacles, assignment, occupied):
    if len(assignment) == square_count:
        if isCovered(rows, cols, len(obstacles), occupied):
            return assignment
        else: # what if isCovered == False
            return None
    # var_to_assign = len(assignment)
    for new_value in orderDomainValue(domain): # order domain values in descending order of square size
        consistent, new_occupied = isConsistent(rows, cols, len(obstacles), square_count-len(assignment), new_value, occupied, max_square_size)
        if not consistent:
            continue
        assignment.append(new_value)
        occupied.update(new_occupied)
        inference_result, removed_domain = forwardChecking(domain, occupied, assignment, square_count)
        if inference_result:
            result = backtrack(rows, cols, square_count, domain, max_square_size, obstacles, assignment, occupied)
            if result != None:
                return result
            # restore the domains
            domain.update(removed_domain)
        assignment.pop()
    return None


def orderDomainValue(domain):
    order_values = []
    for square in domain:
        heapq.heappush(order_values, (-1*square[0], square[1], square[2]))
    order_domain = []
    while order_values:
        square = heapq.heappop(order_values)
        order_domain.append((-1*square[0], square[1], square[2]))
    return order_domain


# check 1. overlap; 2. obstacles; check whether the whole rectangle is covered (num of remaining cells vs max size square)
def isConsistent(rows, cols, num_obstacles, square_left, new_value, occupied, max_square_size): # faster?: maintain a set of occupied coordinates?
    square_size = new_value[0]
    row = new_value[1]
    col = new_value[2]
    new_occupied = set()
    for i in range(row, row+square_size):
        for j in range(col, col+square_size):
            if (i, j) in occupied:
                return False, new_occupied
            new_occupied.add((i, j))

    rectangle_size = rows * cols - num_obstacles
    num_unoccupied = rectangle_size - len(occupied) - len(new_occupied)
    if num_unoccupied < square_left-1 or num_unoccupied > (square_left-1)*max_square_size*max_square_size:
        return False, new_occupied
    
    return True, new_occupied


def isCovered(rows, cols, num_of_obstacles, occupied):
    rectangle_size = rows * cols - num_of_obstacles
    filled_size = len(occupied)
    return rectangle_size == filled_size


def forwardChecking(domain, occupied, assignment, square_count): # check overlap
    removed_domain = set()
    if len(assignment) == square_count:
        return True, removed_domain
    for square in domain:
        square_size = square[0]
        row = square[1]
        col = square[2]
        isValid = True
        for i in range(row, row+square_size):
            for j in range(col, col+square_size):
                if (i, j) in occupied:
                    isValid = False
                    removed_domain.add(square)
                    break
            if not isValid:
                break
    if len(domain) == len(removed_domain):
        return False, removed_domain
    else:
        domain.difference_update(removed_domain)
        return True, removed_domain
    

if __name__ == "__main__":
    start_time = time.time()
    file_path = "project 2.2 task 2 test cases/public_003.json"
    with open(file_path, 'r') as f:
        input = json.load(f)
    result = solve_CSP(input)
    print("Time taken: %s seconds" % (time.time() - start_time))
    print("Result:", result)