import random
import json
import time

def local_search(testCase: dict, max_restarts: int = 1000, max_iterations: int = 10000, debug: bool = False) -> list:
    """
    Performs a random-restart hill climbing search for the CSP defined in testCase.

    Args:
        testCase (dict): A dictionary containing:
            - "count": Number of partitions needed.
            - "minSum": List of values to be partitioned.
            - "maxSum": The size of each partition.
        max_restarts (int): Max number of random restarts allowed.
        max_iterations (int): Max total hill climbing iterations allowed.
        debug (bool): If True, prints debug output.

    Returns:
        list: A list of partition solutions (one representative element per subset).
    """

    values = testCase["values"]
    count = testCase["count"]
    minSum = testCase["minSum"]
    maxSum = testCase["maxSum"]

    current = None
    num_restart = 0
    while num_restart <= max_restarts and (current == None or not isGoal(current, minSum, maxSum)):
        current = random_initial_state(values, count)
        current = search(current, count, minSum, maxSum, max_iterations)
        num_restart += 1
    return current


def search(current, count, minSum, maxSum, max_iterations): # eval_fn = total number of constraints violated in each slot
    for k in range(max_iterations):
        # current_cost = evaluate(current, minSum, maxSum)
        slot_number = random.randint(0, count-1)
        value_to_remove = random.choice(current[slot_number])
        source_original_cost = evaluate([current[slot_number]], minSum, maxSum)
        current[slot_number].remove(value_to_remove)
        better_found = False
        for i in range(count):
            if i != slot_number:
                destination_original_cost = evaluate([current[i]], minSum, maxSum)
                current[i].append(value_to_remove)
                new_cost = evaluate([current[slot_number], current[i]], minSum, maxSum)
                cost_diff = new_cost - source_original_cost - destination_original_cost
                if cost_diff < 0:
                    better_found = True
                    break
                current[i].remove(value_to_remove)
        if not better_found:
            current[slot_number].append(value_to_remove)
            continue
    return current
        

def isGoal(current, minSum, maxSum):
    return evaluate(current, minSum, maxSum) == 0


def evaluate(current, minSum, maxSum):
    violations = 0
    for slot in current:
        sum_slot = sum(slot)
        slot_in_set = set(slot)
        if len(slot) != len(slot_in_set):
            violations += (len(slot) - len(slot_in_set))
        if sum_slot < minSum:
            violations += (minSum - sum_slot)
        if sum_slot > maxSum:
            violations += (sum_slot - maxSum)
    return violations


def random_initial_state(values, count):
    random.shuffle(values)
    current = []
    size_each_slot = len(values) // count
    for i in range(count):
        if i == count-1:
            slot = values[i*size_each_slot:]
        else:
            slot = values[i*size_each_slot: (i+1)*size_each_slot]
        current.append(slot)
    return current


if __name__ == "__main__":
    start_time = time.time()
    file_path = "project 2.2 test cases/public_8.json"
    with open(file_path, 'r') as f:
        input = json.load(f)
    result = local_search(input, debug=True)
    print("Time taken: %s seconds" % (time.time() - start_time))
    print("Result:", result)