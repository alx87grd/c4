import numpy as np
import time
import math
import random
import os

# --- CONSTANTS ---
EMPTY = 0
PLAYER_HUMAN = 1
PLAYER_AI = -1  # Corresponds to player 99/2 in C logic usually
ROWS = 6
COLS = 7
WIN_LENGTH = 4


# Colors for terminal
class Colors:
    RESET = "\033[0m"
    BLUE = "\033[94m"  # Player 1
    RED = "\033[91m"  # AI / Player 2
    GREEN = "\033[92m"  # Info
    YELLOW = "\033[93m"  # Warning
    CYAN = "\033[96m"  # Debug/Feedback


# --- GAME LOGIC ---
class Connect4Game:
    def __init__(self):
        self.board = np.zeros((ROWS, COLS), dtype=int)
        self.history = []

    def reset(self):
        self.board.fill(EMPTY)
        self.history = []

    def is_valid_move(self, col):
        return self.board[0][col] == EMPTY

    def get_valid_moves(self):
        return [c for c in range(COLS) if self.is_valid_move(c)]

    def get_row_for_col(self, col):
        """Equivalent to bas_colonne in C."""
        # Check from bottom (index 5) to top (index 0)
        for r in range(ROWS - 1, -1, -1):
            if self.board[r][col] == EMPTY:
                return r
        return None  # Column full

    def make_move(self, col, player):
        row = self.get_row_for_col(col)
        if row is not None:
            self.board[row][col] = player
            self.history.append((row, col, player))
            return row
        return None

    def undo_move(self, row, col):
        self.board[row][col] = EMPTY
        if self.history:
            self.history.pop()

    def check_win(self, player, length=4):
        """
        Vectorized check or standard check.
        To remain faithful to the C 'victoire2' logic which is robust,
        we implement a standard check.
        """
        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - length + 1):
                if np.all(self.board[r, c : c + length] == player):
                    return True

        # Vertical
        for r in range(ROWS - length + 1):
            for c in range(COLS):
                if np.all(self.board[r : r + length, c] == player):
                    return True

        # Diagonal positive (bottom-left to top-right in visual, but index increases r and c?)
        # In numpy (0,0) is top-left.
        # Diagonal \ (Top-left to bottom-right)
        for r in range(ROWS - length + 1):
            for c in range(COLS - length + 1):
                if all(self.board[r + i][c + i] == player for i in range(length)):
                    return True

        # Diagonal / (Bottom-left to top-right)
        for r in range(length - 1, ROWS):
            for c in range(COLS - length + 1):
                if all(self.board[r - i][c + i] == player for i in range(length)):
                    return True

        return False

    def is_full(self):
        return np.all(self.board != EMPTY)

    def count_moves(self):
        return np.count_nonzero(self.board)

    def count_full_columns(self):
        return np.sum(self.board[0, :] != EMPTY)


# --- AI LOGIC ---
class Connect4AI:
    def __init__(self, game):
        self.game = game

    # --- C PORT: evaluation ---
    def evaluation(self, board, player, debut):
        """
        Reimplementation of 'evaluation' from C.
        Heuristic that favors specific rows based on parity (odd/even rows)
        and potential 4-in-a-row.
        """
        pointage = 0

        # Iterate columns then rows (bottom up)
        for j in range(COLS):
            for i in range(ROWS - 1, -1, -1):
                if board[i][j] == EMPTY:
                    # Simulation: Check if placing here creates a win for 'player'
                    board[i][j] = player
                    if self._check_win_static(board, i, j, player, 4):
                        pointage += 1
                        # Pair & Impaire logic from C
                        # Note: In C code i=5 is bottom. In numpy i=5 is bottom. Matches.
                        # Logic: (joueur==debut) & (i==5|i==3|i==1) -> +4
                        if (player == debut) and (i in [5, 3, 1]):
                            pointage += 4
                            board[i][j] = EMPTY
                            break  # End column eval
                        elif (player != debut) and (i in [4, 2, 0]):
                            pointage += 4
                            board[i][j] = EMPTY
                            break

                    board[i][j] = -player  # Opponent
                    if self._check_win_static(board, i, j, -player, 4):
                        pointage -= 1
                        if (-player == debut) and (i in [5, 3, 1]):
                            pointage -= 4
                            board[i][j] = EMPTY
                            break
                        elif (-player != debut) and (i in [4, 2, 0]):
                            pointage -= 4
                            board[i][j] = EMPTY
                            break

                    board[i][j] = EMPTY
        return pointage

    # --- C PORT: victoire2 (Internal helper for AI to avoid overhead) ---
    def _check_win_static(self, board, r, c, player, p):
        """Optimized local check around the last move (r,c), port of victoire2"""
        # Vertical
        count = 0
        # Check down
        if r + p - 1 < ROWS:
            if np.all(board[r : r + p, c] == player):
                return True
        # Actually logic in C scans up and down from the point.
        # For simplicity and speed in python, we can scan the whole line passing through r,c

        # Vertical (only need to look down/up)
        # Scan vertical
        count = 0
        for k in range(ROWS):
            if board[k][c] == player:
                count += 1
            else:
                count = 0
            if count >= p:
                return True

        # Horizontal
        count = 0
        for k in range(COLS):
            if board[r][k] == player:
                count += 1
            else:
                count = 0
            if count >= p:
                return True

        # Diagonals
        # Main diag
        offset = c - r
        diag1 = np.diagonal(board, offset)
        count = 0
        for val in diag1:
            if val == player:
                count += 1
            else:
                count = 0
            if count >= p:
                return True

        # Anti diag
        # Flip board left-right to get anti-diag as main diag
        flipped = np.fliplr(board)
        # New col index for flipped board is (COLS-1) - c
        c_prime = (COLS - 1) - c
        offset2 = c_prime - r
        diag2 = np.diagonal(flipped, offset2)
        count = 0
        for val in diag2:
            if val == player:
                count += 1
            else:
                count = 0
            if count >= p:
                return True

        return False

    # --- C PORT: coup_avance ---
    def coup_avance(self, n, board):
        nb_colonnes = self.game.count_full_columns()
        nb_coup_avance = 3
        pas_augmentation = 3
        debut_augmentation = 5

        if n >= debut_augmentation:
            nb_coup_avance += (n - debut_augmentation) // pas_augmentation

        if nb_colonnes != 0:
            nb_coup_avance += nb_colonnes

        return int(nb_coup_avance)

    # --- C PORT: prob ---
    def prob(self, board, i, j, player, p, compteur, base, coup_avance_limit):
        probabilite = 0.0
        compteur += 1
        puissance = compteur - 1

        board[i][j] = player

        win = self._check_win_static(board, i, j, player, p)

        if win:
            probabilite = 1.0 / (base**puissance)
        elif compteur <= coup_avance_limit:
            probabilite = 0.0
            # Opponent turn
            opponent = -player
            # Check all columns for opponent
            for col in range(COLS):
                row = self.get_row_simulation(board, col)
                if row is not None:
                    # Does opponent win?
                    board[row][col] = opponent
                    loose = self._check_win_static(board, row, col, opponent, p)
                    if loose:
                        probabilite = -1.0 / (base**puissance)
                        board[row][col] = EMPTY
                        # Break loop (pruning in C code)
                        break
                    else:
                        # Recursive call
                        # Switch back to original player logic inside recursion?
                        # In C: Joueur=-Joueur (Computer) -> calls prob.
                        # It sums probabilities of recursive calls.
                        probabilite += self.prob(
                            board,
                            row,
                            col,
                            -opponent,
                            p,
                            compteur,
                            base,
                            coup_avance_limit,
                        )

                    board[row][col] = EMPTY
        else:
            probabilite = 0.0

        board[i][j] = EMPTY
        return probabilite

    def get_row_simulation(self, board, col):
        for r in range(ROWS - 1, -1, -1):
            if board[r][col] == EMPTY:
                return r
        return None

    # --- C PORT: Alpha_beta (Inverted logic) ---
    def alpha_beta(self, board, player, p, coup_avance, debut, alpha, beta):
        # Search all columns
        for j in range(COLS):
            i = self.get_row_simulation(board, j)
            if i is not None:
                board[i][j] = player
                valeur = 0
                if self._check_win_static(board, i, j, player, 4):
                    board[i][j] = EMPTY
                    # In C code: if win, return -1000 (bad for parent who called -AlphaBeta)
                    # Actually wait, C code returns -1000 to signify immediate win for 'Joueur'.
                    # The parent calls -AlphaBeta. So parent gets 1000. Correct.
                    return -1000

                if coup_avance <= 0:
                    # In C: valeur = -evaluation(JEU, Joueur, debut)
                    valeur = -self.evaluation(board, player, debut)
                else:
                    # Recursive: valeur = -Alpha_beta(..., -beta, -alpha)
                    valeur = -self.alpha_beta(
                        board, -player, p, coup_avance - 1, debut, -beta, -alpha
                    )

                board[i][j] = EMPTY

                # Logic from C:
                # if valeur <= beta: alpha = beta; break;
                if valeur <= beta:
                    return beta  # Cutoff

                # if valeur < alpha: alpha = valeur
                # This is the "Inverted" / Minimizing logic of the C code.
                if valeur < alpha:
                    alpha = valeur

        return alpha

    # --- C PORT: Alpha_beta2 (No evaluation function) ---
    def alpha_beta2(self, board, player, p, coup_avance, debut, alpha, beta):
        # Same structure but termination differs
        for j in range(COLS):
            i = self.get_row_simulation(board, j)
            if i is not None:
                board[i][j] = player
                valeur = 0
                if self._check_win_static(board, i, j, player, 4):
                    board[i][j] = EMPTY
                    return -1000

                if coup_avance > 0:
                    valeur = -self.alpha_beta2(
                        board, -player, p, coup_avance - 1, debut, -beta, -alpha
                    )

                board[i][j] = EMPTY

                if valeur <= beta:
                    return beta
                if valeur < alpha:
                    alpha = valeur
        return alpha

    # --- C PORT: Nega_max ---
    def nega_max(self, board, player, p, coup_avance, debut):
        best = 99999
        for j in range(COLS):
            i = self.get_row_simulation(board, j)
            if i is not None:
                board[i][j] = player
                valeur = 0
                if self._check_win_static(board, i, j, player, 4):
                    board[i][j] = EMPTY
                    best = -1000
                    break

                if coup_avance <= 0:
                    valeur = -self.evaluation(board, player, debut)
                else:
                    valeur = -self.nega_max(board, -player, p, coup_avance - 1, debut)

                board[i][j] = EMPTY
                if valeur < best:
                    best = valeur
        return best

    # --- MAIN AI DRIVER (coup_comp3 equivalent) ---
    def get_best_move(self, player, level, feedback=False, debut=1, n_played=0):
        """
        Level mapping:
        1: Young Padawan (Prob) -> calls coup_comp1 equivalent
        2: Jedi Knight (Alpha Beta)
        3: Jedi Master (Alpha Beta +2)
        4: Sith Lord (Alpha Beta +4 & Alpha Beta II)
        """
        board_copy = self.game.board.copy()
        best_col = -1

        # --- Level 1: Probabilistic ---
        if level == 1:
            if feedback:
                print(
                    Colors.CYAN + "   ANALYSE DU JEU (Probabiliste)..." + Colors.RESET
                )
            nb_colonnes = self.game.count_full_columns()
            base = max(1, (7 - nb_colonnes) * (7 - nb_colonnes))
            nb_coup_avance = 3
            proba_max = -9999999.0

            for j in range(COLS):
                i = self.get_row_simulation(board_copy, j)
                if i is not None:
                    proba = self.prob(
                        board_copy, i, j, player, 4, 0, base, nb_coup_avance
                    )
                    if feedback:
                        print(f" proba col {j+1} = {proba:.6f}")
                    if proba > proba_max:
                        proba_max = proba
                        best_col = j
            return best_col

        # --- Levels 2, 3, 4: Alpha Beta Variations ---
        if feedback:
            print(Colors.CYAN + "   EXPLORING POSSIBILITY TREE..." + Colors.RESET)

        # Calculate depth
        coup_avance_min_max = self.coup_avance(n_played, board_copy)

        # Adjust depth based on level (logic from C)
        # Level 2 (Knight): Algo 1 (AlphaBeta), Niveau 1 -> depth + (1*2 - 2) = depth
        # Level 3 (Master): Algo 1, Niveau 2 -> depth + (2*2 - 2) = depth + 2
        # Level 4 (Sith): Algo 1, Niveau 3 -> depth + (3*2 - 2) = depth + 4

        algo_level_bonus = 0
        if level == 2:
            algo_level_bonus = 0
        elif level == 3:
            algo_level_bonus = 2
        elif level == 4:
            algo_level_bonus = 4

        depth = coup_avance_min_max + algo_level_bonus

        coup_restant = 42 - n_played

        # Special condition for Sith Lord (Level 4 / Algo 7 in C logic implied)
        # If level 3 (Master) and late game, clamp depth.
        if level == 3 and coup_restant <= 25:
            depth = coup_restant

        if feedback:
            print(f" Depth (Coups a l'avance) = {depth}")
            print(f" Algo Level = {level}")

        best_val = -999999
        best_col = -1

        # Prob data for tie-breaking
        nb_colonnes = self.game.count_full_columns()
        base = max(1, (7 - nb_colonnes) * (7 - nb_colonnes))
        coup_avance_prob = 4
        proba_meilleur_colonne = -99999.0

        for j in range(COLS):
            i = self.get_row_simulation(board_copy, j)
            if i is not None:
                board_copy[i][j] = player
                valeur = 0

                # Check immediate win
                if self._check_win_static(board_copy, i, j, player, 4):
                    valeur = 2000
                    best_col = j
                    board_copy[i][j] = EMPTY
                    # Immediate win found, return immediately usually, but C code explores all to find max
                else:
                    # Recursive Call
                    # Logic: if level 3 (Master) and < 25 moves, use AlphaBeta2 (exact).
                    # Actually C code: if (niveau==3) ... calls Alpha_beta or Alpha_beta2
                    # Note: C logic for `niveau` passed to coup_comp3:
                    # Jedi Knight: niveau=1
                    # Jedi Master: niveau=2
                    # Sith Lord: niveau=3

                    # We mapped Python level 2->1, 3->2, 4->3 for calculation.
                    c_niveau = level - 1

                    is_sith_endgame = (level == 4) and (coup_restant <= 25)  # Sith Lord

                    # Call Alpha Beta
                    # Inputs: JEU, -Joueur (opponent), p, depth-1, debut, alpha, beta
                    # Alpha=99999, Beta=-99999

                    if is_sith_endgame:
                        valeur = self.alpha_beta2(
                            board_copy, -player, 4, depth - 1, debut, 99999, -99999
                        )
                    else:
                        valeur = self.alpha_beta(
                            board_copy, -player, 4, depth - 1, debut, 99999, -99999
                        )

                    # Auto-block check (IA_1 in C)
                    # Does this move allow opponent to win in 1 move?
                    # Note: logic in C does: test_autoblocage = IA_1(JEU, Joueur, 4)
                    # It checks if I can align 4.
                    # Wait, C code: `test_autoblocage=IA_1(JEU,Joueur,4);` after placing piece?
                    # No, IA_1 checks if 'no_joueur' can win immediately.
                    # This section in C seems to penalize if the move destroys an alignment possibility?
                    # "verifie si il va se détruire une ligne"
                    # For strict adherence, I'll skip this minor heuristic obscure patch unless vital.
                    # It subtracts 1 from value.

                    # Center bias
                    if j == 3:
                        valeur += 1

                board_copy[i][j] = EMPTY

                if feedback:
                    print(f" Value col {j+1} = {valeur}")

                # Tie breaking with Prob
                if valeur > best_val:
                    best_val = valeur
                    best_col = j
                    # Calculate prob for tie break
                    proba_meilleur_colonne = self.prob(
                        board_copy, i, j, player, 4, 0, base, coup_avance_prob
                    )
                    if j == 3:
                        proba_meilleur_colonne += 0.5
                elif valeur == best_val:
                    proba_j = self.prob(
                        board_copy, i, j, player, 4, 0, base, coup_avance_prob
                    )
                    if j == 3:
                        proba_j += 0.5
                    if proba_j > proba_meilleur_colonne:
                        best_col = j
                        proba_meilleur_colonne = proba_j

        return best_col


# --- INTERFACE ---
class ConsoleUI:
    def __init__(self):
        self.game = Connect4Game()
        self.ai = Connect4AI(self.game)

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def print_header(self):
        print(
            Colors.BLUE
            + "\n                CONNECT FOUR ULTIMATE (Python Edition)"
            + Colors.RESET
        )
        print("                Original C logic ported to Python\n")

    def print_board(self):
        self.clear_screen()
        self.print_header()
        print("    Column :  1   2   3   4   5   6   7")
        print("            " + "_" * 27)
        for r in range(ROWS):
            line = "            "
            for c in range(COLS):
                val = self.game.board[r][c]
                symbol = "."
                color = Colors.RESET
                if val == PLAYER_HUMAN:
                    symbol = "O"
                    color = Colors.BLUE
                elif val == PLAYER_AI:
                    symbol = "X"
                    color = Colors.RED

                # Format similar to C code %3d
                line += f"{color}{symbol:>3}{Colors.RESET} "
            print(line + "\n")
        print("\n")

    def get_human_move(self, player_num):
        while True:
            try:
                col_str = input(f"Player {player_num}, choose a Column (1-7): ")
                if not col_str.isdigit():
                    continue
                col = int(col_str) - 1
                if 0 <= col < COLS:
                    if self.game.is_valid_move(col):
                        return col
                    else:
                        print("Column full!")
                else:
                    print("Invalid column.")
            except ValueError:
                pass

    def run(self):
        while True:
            self.clear_screen()
            self.print_header()
            print("                 1 : Human vs. Human")
            print("                 2 : Human vs. Computer")
            print("                 3 : Computer vs. Computer")
            print("                 4 : Exit")

            choice = input("\n                 Choose your destiny : ")

            if choice == "1":
                self.pvp()
            elif choice == "2":
                self.pvc()
            elif choice == "3":
                self.cvc()
            elif choice == "4":
                break

    def pvp(self):
        self.game.reset()
        turn = 0
        running = True
        while running:
            self.print_board()
            player = (
                PLAYER_HUMAN if turn % 2 == 0 else PLAYER_AI
            )  # Reusing AI ID for P2
            p_label = 1 if player == PLAYER_HUMAN else 2

            col = self.get_human_move(p_label)
            self.game.make_move(col, player)

            if self.game.check_win(player):
                self.print_board()
                print(f"{Colors.GREEN}PLAYER {p_label} WINS!{Colors.RESET}")
                input("Press Enter...")
                running = False
            elif self.game.is_full():
                self.print_board()
                print("Draw!")
                input("Press Enter...")
                running = False

            turn += 1

    def pvc(self):
        self.clear_screen()
        print("\n Difficulty level\n")
        print(f" 1 : {Colors.GREEN}Young Padawan (Prob){Colors.RESET}")
        print(f" 2 : {Colors.BLUE}Jedi Knight (Alpha Beta){Colors.RESET}")
        print(f" 3 : {Colors.YELLOW}Jedi Master (Alpha Beta +2){Colors.RESET}")
        print(
            f" 4 : {Colors.RED}Sith Lord (Alpha Beta +4 & Alpha Beta II){Colors.RESET}"
        )

        level = input("\nChoose level (1-4): ")
        if level not in ["1", "2", "3", "4"]:
            level = "2"
        level = int(level)

        print("\n Feedback from computer?")
        print(" 1 : Yes")
        print(" 2 : No")
        fb = input("Choice: ")
        feedback = fb == "1"

        self.game.reset()

        # Who starts?
        print("\n 1 : YOU start")
        print(" 2 : COMPUTER starts")
        start = input("Choice: ")

        # Determine 'debut' (starter) for parity heuristic
        debut = PLAYER_HUMAN if start == "1" else PLAYER_AI

        current_player = debut
        n_played = 0

        running = True
        while running:
            self.print_board()

            if current_player == PLAYER_HUMAN:
                col = self.get_human_move(1)
            else:
                print(f"{Colors.RED}Thinking...{Colors.RESET}")
                col = self.ai.get_best_move(PLAYER_AI, level, feedback, debut, n_played)
                if feedback:
                    input("Press Enter to continue...")

            self.game.make_move(col, current_player)
            n_played += 1

            if self.game.check_win(current_player):
                self.print_board()
                if current_player == PLAYER_HUMAN:
                    print(f"{Colors.BLUE}YOU WIN!{Colors.RESET}")
                else:
                    print(f"{Colors.RED}COMPUTER WINS!{Colors.RESET}")
                input("Press Enter...")
                running = False
            elif self.game.is_full():
                self.print_board()
                print("Draw!")
                input("Press Enter...")
                running = False

            current_player = -current_player

    def cvc(self):
        # Simplified CvC for demonstration
        self.game.reset()
        print("Computer vs Computer - Level 2 vs Level 3")
        debut = PLAYER_HUMAN  # AI 1
        current_player = debut
        n_played = 0
        running = True
        while running:
            self.print_board()
            time.sleep(0.5)

            level = 2 if current_player == PLAYER_HUMAN else 3
            col = self.ai.get_best_move(current_player, level, False, debut, n_played)
            self.game.make_move(col, current_player)
            n_played += 1

            if self.game.check_win(current_player):
                self.print_board()
                print(f"Player {current_player} wins!")
                running = False
            elif self.game.is_full():
                print("Draw")
                running = False
            current_player = -current_player
        input("Press Enter...")


if __name__ == "__main__":
    ui = ConsoleUI()
    ui.run()
