
import random
import math


def objective(x):
    return (x - 3) ** 2


def simulated_annealing(initial_state, temperature,
                       cooling_rate, min_temperature,
                       max_iterations, seed):

    random.seed(seed)

    current = initial_state
    current_cost = objective(current)

    best = current
    best_cost = current_cost

    for i in range(max_iterations):

        if temperature <= min_temperature:
            break

        # Generate neighbouring state
        candidate = current + random.uniform(-1, 1)
        candidate_cost = objective(candidate)

        delta = candidate_cost - current_cost

        # Accept or reject candidate
        if delta < 0 or random.random() < math.exp(-delta / temperature):

            current = candidate
            current_cost = candidate_cost

            if current_cost < best_cost:
                best = current
                best_cost = current_cost

        # Reduce temperature
        temperature *= cooling_rate

    print("Best State (x):", format(best, ".6f"))
    print("Minimum Function Value:", format(best_cost, ".8f"))


# Test Cases
test_cases = {
    1: (3, 100, 0.95, 0.01, 500, 1),
    2: (-5, 100, 0.95, 0.01, 500, 42),
    3: (9, 100, 0.95, 0.01, 500, 7),
    4: (0, 1, 0.9, 0.01, 500, 10),
    5: (10, 100, 0.5, 0.01, 100, 21)
}

# Input
n = int(input("Enter test case number: "))

if n in test_cases:
    simulated_annealing(*test_cases[n])
else:
    print("Invalid test case.")
