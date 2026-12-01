
import heapq

graph1 = {
    'A': {'B': 1, 'C': 2, 'H': 7},
    'B': {'D': 4, 'E': 6},
    'C': {'F': 3, 'G': 2},
    'D': {'E': 7},
    'E': {},
    'F': {'H': 1},
    'G': {'H': 2},
    'H': {}
}

heuristic1 = {
    'A': 5, 'B': 3, 'C': 4, 'D': 2,
    'E': 6, 'F': 3, 'G': 1, 'H': 0
}

graph2 = {
    'A': {'B': 2},
    'B': {'A': 2},
    'C': {}
}

heuristic2 = {'A': 2, 'B': 1, 'C': 0}


def a_star(graph, heuristic, start, goal):

    if start not in graph:
        print("Start node does not exist.")
        return

    if goal not in graph:
        print("Goal node does not exist.")
        return

    pq = [(heuristic[start], 0, start)]
    g = {start: 0}
    parent = {start: None}

    while pq:

        f, cost, current = heapq.heappop(pq)
        
        if cost != g[current]:
            continue

        if current == goal:
            path = []
            node = goal

            while node is not None:
                path.append(node)
                node = parent[node]

            path.reverse()

            print("Optimal Path:", " -> ".join(path))
            print("Total Cost:", cost)
            return

        for neighbour, weight in graph[current].items():

            new_cost = cost + weight

            if new_cost < g.get(neighbour, float('inf')):

                g[neighbour] = new_cost
                parent[neighbour] = current

                f_cost = new_cost + heuristic[neighbour]

                heapq.heappush(
                    pq, (f_cost, new_cost, neighbour)
                )

    print("No path exists.")


data = input("input:").split()

if len(data) == 2:
    graph = graph1
    heuristic = heuristic1
    start, goal = data

elif len(data) == 3:
    choice, start, goal = data

    if choice == '1':
        graph = graph1
        heuristic = heuristic1
    elif choice == '2':
        graph = graph2
        heuristic = heuristic2
    else:
        print("Invalid graph choice.")
        exit()

else:
    print("Invalid input.")
    exit()

a_star(graph, heuristic, start, goal)
