import heapq
from collections import deque
import time

def solve_CSP(input_dict):
    """
    Solve the CSP problem with the given domains and constraints
    Args:
        input_dict: {
            "domains": {
                Dict{string: List[int]}
                e.g. "A": List[int],     # this is the domain/possible values of variable A
                     "B": List[int],
                     ...
            },
            "constraints": {
                Dict{(string, string): function}
                    e.g. ("A", "B"): lambda function,
                    ...
            }
        }

    Returns:
        output: Dict{string: int}, dictionary of variable name -> value
            {"A": 3, "B": 1, ...}
    """
    # YOUR CODE HERE. Do not change the name of the function
    domains = {variable: set(domain) for variable, domain in input_dict["domains"].items()}  # domains may be changed after every assignment
    constraints = normalize_constraints(input_dict["constraints"])
    assignment = {}
    neighbors = findNeighbors(domains, input_dict["constraints"])
    if not AC_3(domains, constraints, neighbors):
        return None
    result = backtrack(domains, constraints, assignment, neighbors)
    if result != None:
        sorted_result = sorted(result.items())
        result = dict(sorted_result)
    return result


def normalize_constraints(constraints):
    normalized = {}
    for (a, b), f in constraints.items():
        normalized[(a, b)] = f
        normalized[(b, a)] = lambda y, x, f=f: f(x, y)
    return normalized


def findNeighbors(domains, constraints):
    neighbors = {variable: [] for variable in domains.keys()}
    for variable_1, variable_2 in constraints.keys():
        neighbors[variable_1].append(variable_2)
        neighbors[variable_2].append(variable_1)
    return neighbors


def AC_3(domains, constraints, neighbors):
    queue = deque([(var_1, var_2) for var_1 in neighbors for var_2 in neighbors[var_1]])
    while queue:
        var_1, var_2 = queue.popleft()
        if revise(var_1, var_2, domains, constraints):
            if len(domains[var_1]) == 0:  # domain wipe-out
                return False
            for anotherVariable in neighbors[var_1]:
                if anotherVariable != var_2:
                    queue.append((anotherVariable, var_1))
    return True


def revise(variable_1, variable_2, domains, constraints):
    revised = False
    valuesToRemove = []
    for value_1 in list(domains[variable_1]):
        match = False
        for value_2 in domains[variable_2]:         
            if constraints[(variable_1, variable_2)](value_1, value_2):
                match = True
                break
        if not match:
            valuesToRemove.append(value_1)
            revised = True
    domains[variable_1].difference_update(valuesToRemove)
    return revised


def selectVariable(domains, assignment, neighbors): # maintain domain size in a heap queue? and also number of constraints relevant to it?
    variablePriority = [] # a priority queue (min heap): first compare domain size, then compare constraint size
    for variable in domains.keys():
        if variable not in assignment:
            domainSize = len(domains[variable])
            constraintSize = 0
            # for anotherVariable in domains.keys():
            #     if anotherVariable != variable and anotherVariable not in assignment:
            #         if (variable, anotherVariable) in constraints or (anotherVariable, variable) in constraints:
            #             constraintSize += 1
            for anotherVariable in neighbors[variable]:
                if anotherVariable not in assignment:
                    constraintSize += 1
            constraintSize *= -1
            heapq.heappush(variablePriority, (domainSize, constraintSize, variable))
    return heapq.heappop(variablePriority) # return a tuple


def orderDomainValues(domains, constraints, var, assignment, neighbors): 
    orderDomainInDic = []
    for value in domains[var]:
        assignment[var] = value
        numOfValueToRemove = 0
        isValid = True
        for anotherVariable in neighbors[var]:
            if anotherVariable not in assignment:
                valueToRemove = []
                for anotherValue in domains[anotherVariable]:
                    if constraints[(var, anotherVariable)](value, anotherValue) == False:
                        valueToRemove.append(anotherValue)
                if len(valueToRemove) == len(domains[anotherVariable]):
                    isValid = False
                    break
                numOfValueToRemove += len(valueToRemove)
        if isValid:
            heapq.heappush(orderDomainInDic, (numOfValueToRemove, value))
        del assignment[var]
    orderDomain = []
    while orderDomainInDic:
        value = heapq.heappop(orderDomainInDic)[1]
        orderDomain.append(value)
    return orderDomain


def forwardChecking(domains, constraints, var, value, assignment, neighbors):
    removedValues = {}
    for anotherVariable in neighbors[var]:
        if anotherVariable not in assignment:
            removedValues[anotherVariable] = []
            for anotherValue in domains[anotherVariable]:
                if constraints[(var, anotherVariable)](value, anotherValue) == False:
                    removedValues[anotherVariable].append(anotherValue)
            if len(domains[anotherVariable]) == len(removedValues[anotherVariable]):
                return False, removedValues
    for variable in removedValues.keys():
        if removedValues[variable]:
            domains[variable].difference_update(removedValues[variable])
    return True, removedValues


def checkConsistency(var, value, assignment, constraints, neighbors):
    for anotherVariable in neighbors[var]:
        if anotherVariable in assignment:
            anotherValue = assignment[anotherVariable]
            isConsistent = constraints[(var, anotherVariable)](value, anotherValue)
            if (not isConsistent):
                return False
    return True


def backtrack(domains, constraints, assignment, neighbors):
    if (len(assignment) == len(domains)):
        return assignment
    var = selectVariable(domains, assignment, neighbors)[2]
    for value in orderDomainValues(domains, constraints, var, assignment, neighbors): 
        isConsistent = checkConsistency(var, value, assignment, constraints, neighbors)
        if not isConsistent:
            continue
        assignment[var] = value
        inferenceResult, removedValues = forwardChecking(domains, constraints, var, value, assignment, neighbors)
        if inferenceResult == True:
            result = backtrack(domains, constraints, assignment, neighbors)
            if result != None:
                return result
            for variable in removedValues:
                if removedValues[variable]:
                    domains[variable].update(removedValues[variable])
        del assignment[var]
    return None

if __name__ == "__main__":
    start_time = time.time()
    public_7 = {
    'domains' : {
        '0' : [5,4,3,2,1],
        '1' : list(range(1,1024)),
        '2' : list(range(1,1024)),
        '3' : list(range(1,1024)),
        '4' : list(range(1,1024)),
        '5' : list(range(1,1024)),
        '6' : list(range(1,1024)),
        '7' : list(range(1,1024)),
        '8' : list(range(1,1024)),
        '9' : list(range(1,1024)),
    },
    'constraints' : {
        ("0", "1") : lambda x, y : y % x == 0 and x != y,
        ("1", "2") : lambda x, y : y % x == 0 and x != y,
        ("2", "3") : lambda x, y : y % x == 0 and x != y,
        ("3", "4") : lambda x, y : y % x == 0 and x != y,
        ("4", "5") : lambda x, y : y % x == 0 and x != y,
        ("5", "6") : lambda x, y : y % x == 0 and x != y,
        ("6", "7") : lambda x, y : y % x == 0 and x != y,
        ("7", "8") : lambda x, y : y % x == 0 and x != y,
        ("8", "9") : lambda x, y : y % x == 0 and x != y
    }
}
    assignment = solve_CSP(public_7)
    print(assignment)
    print("Time taken: %s seconds" % (time.time() - start_time))