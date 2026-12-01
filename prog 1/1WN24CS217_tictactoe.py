board = [" " for _ in range(9)]

HUMAN = "X"
COMPUTER = "O"


def display_board():
    print()
    for i in range(0, 9, 3):
        print(board[i], "|", board[i + 1], "|", board[i + 2])
        if i < 6:
            print("--+---+--")
    print()


def check_winner(player):
    combinations = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6)
    ]

    for a, b, c in combinations:
        if board[a] == player and board[b] == player and board[c] == player:
            return True

    return False


def is_full():
    return " " not in board


def minimax(is_maximizing):
    if check_winner(COMPUTER):
        return 1

    if check_winner(HUMAN):
        return -1

    if is_full():
        return 0

    if is_maximizing:
        best_score = -float("inf")

        for i in range(9):
            if board[i] == " ":
                board[i] = COMPUTER
                score = minimax(False)
                board[i] = " "
                best_score = max(best_score, score)

        return best_score

    else:
        best_score = float("inf")

        for i in range(9):
            if board[i] == " ":
                board[i] = HUMAN
                score = minimax(True)
                board[i] = " "
                best_score = min(best_score, score)

        return best_score


def best_move():
    best_score = -float("inf")
    move = -1

    for i in range(9):
        if board[i] == " ":
            board[i] = COMPUTER
            score = minimax(False)
            board[i] = " "

            if score > best_score:
                best_score = score
                move = i

    return move


def human_move():
    while True:
        try:
            row, col = map(int, input("Enter row and column: ").split())

            if row < 1 or row > 3 or col < 1 or col > 3:
                print("Invalid position")
                continue

            position = (row - 1) * 3 + (col - 1)

            if board[position] != " ":
                print("Position already occupied")
                continue

            board[position] = HUMAN
            break

        except ValueError:
            print("Enter row and column")


def computer_move():
    move = best_move()
    board[move] = COMPUTER

    row = move // 3 + 1
    col = move % 3 + 1

    print("Computer places O in position:", (row, col))


def play_game():
    print("TIC-TAC-TOE USING MINIMAX")
    print("Human: X")
    print("Computer: O")

    while True:
        first = input("Who plays first? (H/C): ").upper()

        if first == "H" or first == "C":
            break

        print("Enter H for Human or C for Computer")

    current_player = first

    display_board()

    while True:
        if current_player == "C":
            computer_move()
            display_board()

            if check_winner(COMPUTER):
                print("Computer Wins")
                break

            if is_full():
                print("Game Draw")
                break

            current_player = "H"

        else:
            human_move()
            display_board()

            if check_winner(HUMAN):
                print("Human Player Wins")
                break

            if is_full():
                print("Game Draw")
                break

            current_player = "C"


play_game()