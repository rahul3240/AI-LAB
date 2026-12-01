
def hill_climbing(graph, values, initial_state):

    if initial_state not in graph or initial_state not in values:
        print("Invalid initial state.")
        return

    current = initial_state

    while True:

        best_neighbour = current

        for neighbour in graph[current]:

            if neighbour not in values:
                continue

            if values[neighbour] > values[best_neighbour]:
                best_neighbour = neighbour

        if best_neighbour == current:
            break

        current = best_neighbour

    print("Final State:", current)
    print("Evaluation Value:", values[current])


# Test Case 1
graph1 = {
    'A': ['B', 'C'],
    'B': ['D', 'E'],
    'C': ['F', 'G'],
    'D': [], 'E': [], 'F': [], 'G': []
}
values1 = {
    'A': 2, 'B': 4, 'C': 5,
    'D': 7, 'E': 6, 'F': 8, 'G': 9
}

# Test Case 2
graph2 = {'A': ['B', 'C'], 'B': [], 'C': []}
values2 = {'A': 10, 'B': 5, 'C': 7}

# Test Case 3
graph3 = {'A': ['B'], 'B': []}
values3 = {'A': 3, 'B': 8}

# Test Case 4
graph4 = {
    'A': ['B', 'C'],
    'B': ['D'],
    'C': ['E'],
    'D': [], 'E': []
}
values4 = {'A': 3, 'B': 8, 'C': 5, 'D': 6, 'E': 10}

# Test Case 5
graph5 = {'A': ['B', 'C'], 'B': [], 'C': []}
values5 = {'A': 5, 'B': 5, 'C': 5}

# Test Case 6
graph6 = {'A': ['B', 'C'], 'B': [], 'C': []}
values6 = {'A': 9, 'B': 6, 'C': 4}

# Test Case 7
graph7 = {'A': ['B', 'C', 'D'], 'B': [], 'C': [], 'D': []}
values7 = {'A': 2, 'B': 5, 'C': 9, 'D': 7}

# Test Case 8
graph8 = {'A': []}
values8 = {'A': 5}

# Test Case 9
graph9 = {'A': ['B'], 'B': []}
values9 = {'A': 3, 'B': 8}

# Test Case 10
graph10 = {
    'A': ['B', 'C'],
    'B': ['D'],
    'C': ['E'],
    'D': [], 'E': []
}
values10 = {'A': 2, 'B': 8, 'C': 4, 'D': 6, 'E': 10}


# Store all test cases
test_cases = {
    1: (graph1, values1, 'A'),
    2: (graph2, values2, 'A'),
    3: (graph3, values3, 'A'),
    4: (graph4, values4, 'A'),
    5: (graph5, values5, 'A'),
    6: (graph6, values6, 'A'),
    7: (graph7, values7, 'A'),
    8: (graph8, values8, 'A'),
    9: (graph9, values9, 'X'),
    10: (graph10, values10, 'A')
}

# Read test case number
n = int(input("Enter the test case number:"))

if n not in test_cases:
    print("Invalid test case.")
else:
    graph, values, initial_state = test_cases[n]
    hill_climbing(graph, values, initial_state)
