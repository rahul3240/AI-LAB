
import math

def alpha_beta(node, depth, alpha, beta, maximizing, pruned):

    if isinstance(node, int):
        return node

    if maximizing:
        best = -math.inf

        for i, child in enumerate(node):
            value = alpha_beta(
                child, depth + 1,
                alpha, beta, False, pruned
            )

            best = max(best, value)
            alpha = max(alpha, best)

            if alpha >= beta:
                pruned[0] += len(node) - i - 1
                break

        return best

    else:
        best = math.inf

        for i, child in enumerate(node):
            value = alpha_beta(
                child, depth + 1,
                alpha, beta, True, pruned
            )

            best = min(best, value)
            beta = min(beta, best)

            if alpha >= beta:
                pruned[0] += len(node) - i - 1
                break

        return best


def run_test_case(number, tree):

    print("\n==============================")
    print("TEST CASE", number)
    print("==============================")

    print("Game Tree:", tree)

    pruned = [0]

    result = alpha_beta(
        tree, 0,
        -math.inf,
        math.inf,
        True,
        pruned
    )

    print("Optimal Value:", result)
    print("Pruned Branches:", pruned[0])


if __name__ == "__main__":

    test_cases = [

        [[3, 5], [6, 9]],

        [[2, 7], [1, 8]],

        [[3, 5], [2, 9]],

        [
            [[3, 5], [6, 9]],
            [[1, 2], [0, -1]]
        ],

        [
            [[4, 6], [7, 3]],
            [[2, 1], [8, 9]],
            [[5, 6], [4, 2]]
        ]
    ]

    for i, tree in enumerate(test_cases, 1):
        run_test_case(i, tree)
