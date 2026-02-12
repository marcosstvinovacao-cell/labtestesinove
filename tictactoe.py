#!/usr/bin/env python3
import random

def print_board(b):
    print()
    print(f" {b[0]} | {b[1]} | {b[2]} ")
    print("---+---+---")
    print(f" {b[3]} | {b[4]} | {b[5]} ")
    print("---+---+---")
    print(f" {b[6]} | {b[7]} | {b[8]} ")
    print()

def check_win(b):
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for a,c,d in wins:
        if b[a] == b[c] == b[d] and b[a] != ' ':
            return b[a]
    return None

def is_draw(b):
    return all(s != ' ' for s in b)

def available_moves(b):
    return [i for i, v in enumerate(b) if v == ' ']

def get_move(b, player):
    while True:
        try:
            s = input(f"Jogador {player}, escolha uma posição (1-9): ")
            i = int(s) - 1
            if i < 0 or i > 8:
                print("Escolha um número entre 1 e 9.")
                continue
            if b[i] != ' ':
                print("Posição já ocupada. Tente outra.")
                continue
            return i
        except ValueError:
            print("Entrada inválida. Digite um número de 1 a 9.")

def minimax(b, depth, is_maximizing, computer, human, max_depth):
    winner = check_win(b)
    if winner == computer:
        return 1, None
    if winner == human:
        return -1, None
    if is_draw(b):
        return 0, None
    if max_depth is not None and depth >= max_depth:
        return 0, None

    if is_maximizing:
        best_score = -999
        best_move = None
        for m in available_moves(b):
            b[m] = computer
            score, _ = minimax(b, depth + 1, False, computer, human, max_depth)
            b[m] = ' '
            if score > best_score:
                best_score = score
                best_move = m
        return best_score, best_move
    else:
        best_score = 999
        best_move = None
        for m in available_moves(b):
            b[m] = human
            score, _ = minimax(b, depth + 1, True, computer, human, max_depth)
            b[m] = ' '
            if score < best_score:
                best_score = score
                best_move = m
        return best_score, best_move

def computer_move(b, computer, human, difficulty):
    if difficulty == 'easy':
        return random.choice(available_moves(b))
    if difficulty == 'medium':
        _, move = minimax(b, 0, True, computer, human, 3)
        if move is None:
            return random.choice(available_moves(b))
        return move
    # impossible
    _, move = minimax(b, 0, True, computer, human, None)
    if move is None:
        return random.choice(available_moves(b))
    return move

def main():
    positions = "1 2 3\n4 5 6\n7 8 9"
    print("Tic-Tac-Toe\nPosições: ")
    print(positions)

    mode = None
    while mode not in ('1', '2'):
        mode = input("Escolha modo: 1) Dois jogadores  2) Jogar contra computador [2]: ") or '2'

    difficulty = 'medium'
    if mode == '2':
        d = None
        while d not in ('1', '2', '3'):
            d = input("Dificuldade: 1) Fácil 2) Médio 3) Impossível [2]: ") or '2'
        difficulty = {'1': 'easy', '2': 'medium', '3': 'impossible'}[d]
        starter = None
        while starter not in ('j', 'c'):
            starter = input("Quem começa? j) Jogador  c) Computador [j]: ") or 'j'
        human, computer = ('X', 'O') if starter == 'j' else ('O', 'X')
    else:
        human = 'X'
        computer = None

    while True:
        board = [' '] * 9
        current = 'X'
        while True:
            print_board(board)
            if mode == '1':
                move = get_move(board, current)
            else:
                if current == human:
                    move = get_move(board, human)
                else:
                    move = computer_move(board, computer, human, difficulty)
                    print(f"Computador joga na posição {move + 1}.")
            board[move] = current
            winner = check_win(board)
            if winner:
                print_board(board)
                print(f"Jogador {winner} venceu!\n")
                break
            if is_draw(board):
                print_board(board)
                print("Empate!\n")
                break
            current = 'O' if current == 'X' else 'X'

        again = input("Jogar novamente? (s/n): ")
        if not again.lower().startswith('s'):
            break

if __name__ == '__main__':
    main()
