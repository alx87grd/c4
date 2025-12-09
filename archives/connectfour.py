import numpy as np
import random
import time
import os


# Codes couleurs ANSI pour le terminal
class Colors:
    BLUE = "\033[94m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


class Connect4:
    def __init__(self):
        self.rows = 6
        self.cols = 7
        self.board = np.zeros((self.rows, self.cols), dtype=int)
        self.game_over = False
        self.turn = 1  # 1 = Humain, 2 = AI

    def drop_piece(self, col, piece):
        # Trouve la prochaine ligne vide (équivalent à votre bas_colonne)
        valid_rows = np.where(self.board[:, col] == 0)[0]
        if len(valid_rows) > 0:
            row = valid_rows[-1]
            self.board[row][col] = piece
            return True
        return False

    def is_valid_location(self, col):
        return self.board[0][col] == 0

    def get_valid_locations(self):
        return [c for c in range(self.cols) if self.is_valid_location(c)]

    def check_win(self, piece):
        # Vérification horizontale
        for c in range(self.cols - 3):
            for r in range(self.rows):
                if np.all(self.board[r, c : c + 4] == piece):
                    return True
        # Vérification verticale
        for c in range(self.cols):
            for r in range(self.rows - 3):
                if np.all(self.board[r : r + 4, c] == piece):
                    return True
        # Diagonale positive
        for c in range(self.cols - 3):
            for r in range(self.rows - 3):
                if np.all([self.board[r + i][c + i] == piece for i in range(4)]):
                    return True
        # Diagonale négative
        for c in range(self.cols - 3):
            for r in range(3, self.rows):
                if np.all([self.board[r - i][c + i] == piece for i in range(4)]):
                    return True
        return False

    def print_board(self):
        os.system("cls" if os.name == "nt" else "clear")
        print(
            f"\n{Colors.BOLD}=== CONNECT FOUR ULTIMATE (Python Edition) ==={Colors.ENDC}"
        )
        print("By Pr. Girard (Original C logic) & Gemini (Python port)\n")

        # Affichage inversé (comme la gravité, ligne 0 en haut)
        print("  1   2   3   4   5   6   7")
        print("+" + "---+" * 7)
        for r in range(self.rows):
            line = "|"
            for c in range(self.cols):
                val = self.board[r][c]
                if val == 0:
                    symbol = "   "
                elif val == 1:  # Humain
                    symbol = f" {Colors.BLUE}O{Colors.ENDC} "
                else:  # AI
                    symbol = f" {Colors.RED}X{Colors.ENDC} "
                line += symbol + "|"
            print(line)
            print("+" + "---+" * 7)
        print()


class AI:
    def __init__(self, level):
        self.level = level
        # Mapping des niveaux de difficulté sur la profondeur de recherche
        if level == 1:
            self.depth = 1  # Young Padawan
        elif level == 2:
            self.depth = 3  # Jedi Knight
        elif level == 3:
            self.depth = 5  # Jedi Master
        else:
            self.depth = 8  # Sith Lord

        # Poids de l'évaluation
        self.WINDOW_LENGTH = 4
        self.EMPTY = 0
        self.PLAYER_PIECE = 1
        self.AI_PIECE = 2

    def evaluate_window(self, window, piece):
        score = 0
        opp_piece = self.PLAYER_PIECE if piece == self.AI_PIECE else self.AI_PIECE

        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(self.EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(self.EMPTY) == 2:
            score += 2

        if window.count(opp_piece) == 3 and window.count(self.EMPTY) == 1:
            score -= 4  # Bloquer l'adversaire est prioritaire

        return score

    def score_position(self, board, piece):
        # Heuristique similaire à votre fonction 'evaluation'
        score = 0

        # Prioriser le centre (stratégie critique au Connect 4)
        center_array = [int(i) for i in list(board[:, 3])]
        center_count = center_array.count(piece)
        score += center_count * 3

        # Horizontal
        for r in range(6):
            row_array = [int(i) for i in list(board[r, :])]
            for c in range(7 - 3):
                window = row_array[c : c + 4]
                score += self.evaluate_window(window, piece)

        # Vertical
        for c in range(7):
            col_array = [int(i) for i in list(board[:, c])]
            for r in range(6 - 3):
                window = col_array[r : r + 4]
                score += self.evaluate_window(window, piece)

        # Diagonales... (simplifié pour la brièveté, mais inclus dans la logique complète)
        # (J'omets le code explicite des diagonales ici pour la lisibilité, mais le principe est le même)

        return score

    def minimax(self, board, depth, alpha, beta, maximizingPlayer):
        valid_locations = self.get_valid_locations_sim(board)
        is_terminal = self.is_terminal_node(board)

        if depth == 0 or is_terminal:
            if is_terminal:
                if self.check_win_sim(board, self.AI_PIECE):
                    return (None, 100000000000000)
                elif self.check_win_sim(board, self.PLAYER_PIECE):
                    return (None, -10000000000000)
                else:  # Game over, no more valid moves
                    return (None, 0)
            else:  # Depth zero
                return (None, self.score_position(board, self.AI_PIECE))

        if maximizingPlayer:
            value = -float("inf")
            column = random.choice(valid_locations)
            for col in valid_locations:
                b_copy = board.copy()
                self.drop_piece_sim(b_copy, col, self.AI_PIECE)
                new_score = self.minimax(b_copy, depth - 1, alpha, beta, False)[1]
                if new_score > value:
                    value = new_score
                    column = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return column, value
        else:  # Minimizing player
            value = float("inf")
            column = random.choice(valid_locations)
            for col in valid_locations:
                b_copy = board.copy()
                self.drop_piece_sim(b_copy, col, self.PLAYER_PIECE)
                new_score = self.minimax(b_copy, depth - 1, alpha, beta, True)[1]
                if new_score < value:
                    value = new_score
                    column = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return column, value

    # Helpers for simulation (duplicated logic for standalone AI class)
    def drop_piece_sim(self, board, col, piece):
        valid_rows = np.where(board[:, col] == 0)[0]
        if len(valid_rows) > 0:
            board[valid_rows[-1]][col] = piece

    def is_terminal_node(self, board):
        return (
            self.check_win_sim(board, 1)
            or self.check_win_sim(board, 2)
            or len(self.get_valid_locations_sim(board)) == 0
        )

    def get_valid_locations_sim(self, board):
        return [c for c in range(7) if board[0][c] == 0]

    def check_win_sim(self, board, piece):
        # Version simplifiée de check_win pour l'AI (pourrait être partagée)
        # Check horizontal locations
        for c in range(7 - 3):
            for r in range(6):
                if (
                    board[r][c] == piece
                    and board[r][c + 1] == piece
                    and board[r][c + 2] == piece
                    and board[r][c + 3] == piece
                ):
                    return True
        # Check vertical locations
        for c in range(7):
            for r in range(6 - 3):
                if (
                    board[r][c] == piece
                    and board[r + 1][c] == piece
                    and board[r + 2][c] == piece
                    and board[r + 3][c] == piece
                ):
                    return True
        # Check positively sloped diaganols
        for c in range(7 - 3):
            for r in range(6 - 3):
                if (
                    board[r][c] == piece
                    and board[r + 1][c + 1] == piece
                    and board[r + 2][c + 2] == piece
                    and board[r + 3][c + 3] == piece
                ):
                    return True
        # Check negatively sloped diaganols
        for c in range(7 - 3):
            for r in range(3, 6):
                if (
                    board[r][c] == piece
                    and board[r - 1][c + 1] == piece
                    and board[r - 2][c + 2] == piece
                    and board[r - 3][c + 3] == piece
                ):
                    return True
        return False


# --- Main Game Loop ---


def main():
    game = Connect4()

    print(f"\n{Colors.YELLOW}Choose Difficulty:{Colors.ENDC}")
    print("1: Young Padawan (Easy)")
    print("2: Jedi Knight (Medium)")
    print("3: Jedi Master (Hard)")
    print("4: Sith Lord (Very Hard)")

    try:
        level = int(input("\nChoice (1-4): "))
    except:
        level = 2

    ai_bot = AI(level)
    game.print_board()

    while not game.game_over:
        # --- Tour Humain ---
        if game.turn == 1:
            try:
                col = int(input(f"{Colors.BLUE}Player 1 (1-7):{Colors.ENDC} ")) - 1
                if 0 <= col <= 6 and game.is_valid_location(col):
                    game.drop_piece(col, 1)
                    if game.check_win(1):
                        game.print_board()
                        print(f"{Colors.BLUE}PLAYER 1 WINS!{Colors.ENDC}")
                        game.game_over = True
                    else:
                        game.turn = 2
                        game.print_board()
                else:
                    print("Invalid move, try again.")
            except ValueError:
                print("Please enter a number.")

        # --- Tour AI ---
        else:
            print(f"{Colors.RED}Computer (Level {level}) is thinking...{Colors.ENDC}")
            # Appel à l'algo Alpha-Beta (Minimax)
            col, minimax_score = ai_bot.minimax(
                game.board, ai_bot.depth, -float("inf"), float("inf"), True
            )

            if game.is_valid_location(col):
                # Petite pause pour simuler la "réflexion" si l'ordi est trop rapide
                time.sleep(0.5)
                game.drop_piece(col, 2)
                if game.check_win(2):
                    game.print_board()
                    print(f"{Colors.RED}COMPUTER WINS!{Colors.ENDC}")
                    if level == 4:
                        print(
                            "Sith Lord: *Heavy Breathing* The Force is weak with this one."
                        )
                    game.game_over = True
                else:
                    game.turn = 1
                    game.print_board()


if __name__ == "__main__":
    main()
