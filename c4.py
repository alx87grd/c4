import numpy as np
import time
import math
import random
import os
import sys

# --- CONSTANTS ---
EMPTY = 0
PLAYER_HUMAN = 1
PLAYER_AI = -1
ROWS = 6
COLS = 7
WIN_LENGTH = 4

# Scoring Constants ensuring strict hierarchy: Win > Eval > Noise
SCORE_WIN_BASE = 1_000_000_000
SCORE_EVAL_MAX = 50_000  # Heuristics capped well below Win
SCORE_NOISE_MAX = 20_000  # Noise can override Eval if temp is high, but never Win

# Optimization: Center columns are checked first to maximize pruning
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]


# Colors for terminal
class Colors:
    RESET = "\033[0m"
    BLUE = "\033[94m"  # Player 1 (Jedi)
    RED = "\033[91m"  # AI / Player 2 (Sith)
    GREEN = "\033[92m"  # Info / Padawan
    YELLOW = "\033[93m"  # Warning / Master
    CYAN = "\033[96m"  # Debug/Feedback
    PURPLE = "\033[95m"  # Emperor AI
    BOLD = "\033[1m"
    ORANGE = "\033[38;5;208m"  # Custom AI


# --- BITBOARD PRIMITIVES (The API) ---
class BitboardOps:
    """
    Centralized logic for all bitwise operations on the Connect 4 board.
    """

    def __init__(self):
        self.column_order = [3, 2, 4, 1, 5, 0, 6]

        # Parity masks for Rows 0, 2, 4 (Visual Rows 5, 3, 1)
        self.parity_mask = 0
        for c in range(COLS):
            self.parity_mask |= (
                (1 << (c * 7 + 0)) | (1 << (c * 7 + 2)) | (1 << (c * 7 + 4))
            )

        # Center column mask
        self.center_col_mask = 0
        for i in range(ROWS):
            self.center_col_mask |= 1 << (3 * 7 + i)

    def array_to_bitboard(self, board_array, player):
        position = 0
        mask = 0
        for j in range(COLS):
            for i in range(ROWS - 1, -1, -1):
                if board_array[i][j] != EMPTY:
                    bb_row = 5 - i
                    bit_index = j * 7 + bb_row
                    mask |= 1 << bit_index
                    if board_array[i][j] == player:
                        position |= 1 << bit_index
        return position, mask

    def is_win(self, position):
        m = position & (position >> 7)
        if m & (m >> 14):
            return True
        m = position & (position >> 1)
        if m & (m >> 2):
            return True
        m = position & (position >> 6)
        if m & (m >> 12):
            return True
        m = position & (position >> 8)
        if m & (m >> 16):
            return True
        return False

    def can_play(self, mask, col):
        return (mask & (1 << (col * 7 + 5))) == 0

    def get_valid_columns(self, mask):
        for col in self.column_order:
            if self.can_play(mask, col):
                yield col

    def apply_move(self, position, mask, col):
        bottom = 1 << (col * 7)
        move_bit = (mask + bottom) & ~mask
        new_mask = mask | move_bit
        new_opponent_position = position ^ mask
        return new_opponent_position, new_mask, move_bit

    def get_move_bit(self, mask, col):
        bottom = 1 << (col * 7)
        return (mask + bottom) & ~mask

    def count_stones(self, mask):
        return bin(mask).count("1")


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

    def make_move(self, col, player):
        for r in range(ROWS - 1, -1, -1):
            if self.board[r][col] == EMPTY:
                self.board[r][col] = player
                self.history.append((r, col, player))
                return r
        return None

    def check_win(self, player):
        for r in range(ROWS):
            for c in range(COLS - 3):
                if np.all(self.board[r, c : c + 4] == player):
                    return True
        for r in range(ROWS - 3):
            for c in range(COLS):
                if np.all(self.board[r : r + 4, c] == player):
                    return True
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if all(self.board[r + i][c + i] == player for i in range(4)):
                    return True
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if all(self.board[r - i][c + i] == player for i in range(4)):
                    return True
        return False

    def is_full(self):
        return np.all(self.board != EMPTY)

    def count_full_columns(self):
        return np.sum(self.board[0, :] != EMPTY)


# --- AI CONFIGURATION ---
class AIConfig:
    def __init__(
        self, depth, use_tt, eval_mode, scoring_mode, debut_player, temperature=0
    ):
        self.depth = depth
        self.use_tt = use_tt  # True/False
        self.eval_mode = eval_mode  # 'parity', 'center', 'solver'
        self.scoring_mode = scoring_mode  # 'legacy', 'distance'
        self.debut_player = debut_player  # For parity checks
        self.temperature = temperature  # Noise range (+/- temp)


# --- UNIFIED AI CORE ---
class Connect4AI:
    def __init__(self, game):
        self.game = game
        self.ops = BitboardOps()
        self.transposition_table = {}
        self.nodes_explored = 0

    def reset_stats(self):
        self.nodes_explored = 0
        self.transposition_table = {}

    # --- EVALUATION STRATEGIES ---
    def _eval_parity(self, position, mask, player_id, config):
        """Legacy Parity Heuristic: Scaled to fit new hierarchy."""
        pointage = 0
        debut = config.debut_player

        for col in self.ops.get_valid_columns(mask):
            move_bit = self.ops.get_move_bit(mask, col)
            is_parity = (move_bit & self.ops.parity_mask) != 0

            # Multipliers boosted to fit EVAL range (~1000s)
            BASE = 100
            BONUS = 400

            if self.ops.is_win(position | move_bit):
                pointage += BASE
                if (player_id == debut) and is_parity:
                    pointage += BONUS
                elif (player_id != debut) and not is_parity:
                    pointage += BONUS

            opponent_pos = position ^ mask
            if self.ops.is_win(opponent_pos | move_bit):
                pointage -= BASE
                opponent_id = -player_id
                if (opponent_id == debut) and is_parity:
                    pointage -= BONUS
                elif (opponent_id != debut) and not is_parity:
                    pointage -= BONUS

        return pointage

    def _eval_center(self, position, mask, player_id, config):
        """Emperor Heuristic: Scaled up."""
        opponent_pos = position ^ mask
        my_center = bin(position & self.ops.center_col_mask).count("1")
        opp_center = bin(opponent_pos & self.ops.center_col_mask).count("1")
        # Scale to ~100s range
        return (my_center - opp_center) * 60

    def _eval_solver(self, position, mask, player_id, config):
        return 0

    # --- UNIFIED NEGAMAX CORE ---
    def negamax(self, position, mask, alpha, beta, depth, config, player_id):
        self.nodes_explored += 1

        # 1. Transposition Table
        key = (position, mask)
        if config.use_tt and key in self.transposition_table:
            entry_depth, entry_flag, entry_score = self.transposition_table[key]
            if entry_depth >= depth:
                if entry_flag == 0:
                    return entry_score
                elif entry_flag == 1:
                    alpha = max(alpha, entry_score)
                elif entry_flag == 2:
                    beta = min(beta, entry_score)
                if alpha >= beta:
                    return entry_score

        # 2. Check Opponent Win (Guaranteed)
        opponent_pos = position ^ mask
        if self.ops.is_win(opponent_pos):
            # Return massive negative score
            # Distance metric: penalize taking longer to win
            return -(SCORE_WIN_BASE - self.ops.count_stones(mask))

        # 3. Check Draw
        if self.ops.count_stones(mask) == 42:
            return 0

        # 4. Leaf Evaluation
        if depth == 0:
            val = 0
            if config.eval_mode == "parity":
                val = self._eval_parity(position, mask, player_id, config)
            elif config.eval_mode == "center":
                val = self._eval_center(position, mask, player_id, config)

            # Clamp evaluation so it never touches WIN scores
            return max(-SCORE_EVAL_MAX, min(SCORE_EVAL_MAX, val))

        # 5. Recursion
        score = -float("inf")
        for col in self.ops.get_valid_columns(mask):
            new_pos_opp, new_mask, _ = self.ops.apply_move(position, mask, col)
            val = -self.negamax(
                new_pos_opp, new_mask, -beta, -alpha, depth - 1, config, -player_id
            )

            if val > score:
                score = val
            if score > alpha:
                alpha = score
            if alpha >= beta:
                break

        if config.use_tt:
            flag = 0
            if score <= alpha:
                flag = 2
            elif score >= beta:
                flag = 1
            self.transposition_table[key] = (depth, flag, score)

        return score

    # --- LEVEL 1: PROBABILISTIC ---
    def prob_search(self, position, mask, base, limit):
        best_col = -1
        max_prob = -float("inf")
        stats = {}
        for j in self.ops.get_valid_columns(mask):
            move_bit = self.ops.get_move_bit(mask, j)
            new_pos = position | move_bit
            new_mask = mask | move_bit
            p = self._prob_recursive(new_pos, new_mask, 0, base, limit)
            stats[j] = p * 1000  # Scale up for visibility
            if p > max_prob:
                max_prob = p
                best_col = j
        return best_col, stats

    def _prob_recursive(self, position, mask, count, base, limit):
        count += 1
        puissance = count - 1
        if self.ops.is_win(position):
            return 1.0 / (base**puissance)
        if count <= limit:
            prob = 0.0
            opponent_pos = position ^ mask
            moves = list(self.ops.get_valid_columns(mask))
            if not moves:
                return 0.0
            for col in moves:
                move_bit = self.ops.get_move_bit(mask, col)
                if self.ops.is_win(opponent_pos | move_bit):
                    return -1.0 / (base**puissance)
                new_pos_opp, new_mask, _ = self.ops.apply_move(opponent_pos, mask, col)
                original_player_pos = new_pos_opp ^ new_mask
                prob += self._prob_recursive(
                    original_player_pos, new_mask, count, base, limit
                )
            return prob
        return 0.0

    # --- MAIN ENTRY POINT ---
    def get_best_move(self, player, level, debut=1, n_played=0, custom_config=None):
        # 1. Setup
        p_mask, full_mask = self.ops.array_to_bitboard(self.game.board.tolist(), player)

        # Only reset stats if using TT or clean search needed
        if level == 5 or level == 6:
            pass  # Keep TT for Emperor/Custom
        else:
            self.reset_stats()

        stats = {"level": level, "depth": 0, "scores": {}, "nodes": 0, "message": ""}
        stones = self.ops.count_stones(full_mask)

        # --- LEVEL 1 HANDLING ---
        if level == 1:
            nb_cols = self.game.count_full_columns()
            base = max(1, (7 - nb_cols) ** 2)
            col, scores = self.prob_search(p_mask, full_mask, base, 3)
            stats["message"] = "Young Padawan"
            stats["scores"] = scores
            return col, stats

        # --- CONFIGURE AI ---
        config = None

        if level == 6 and custom_config:
            # Custom Mode
            config = custom_config
            stats["message"] = f"Custom (D={config.depth}, T={config.temperature})"
        else:
            # Standard Modes
            base_depth = 6
            if n_played >= 5:
                base_depth += (n_played - 5) // 3
            base_depth += self.game.count_full_columns()

            temp = 0  # Default no noise

            if level == 2:  # Knight
                config = AIConfig(base_depth, False, "parity", "legacy", debut, temp)
                stats["message"] = "Jedi Knight"
            elif level == 3:  # Master
                depth = base_depth + 2
                mode = "parity"
                if (42 - stones) <= 25:
                    mode, depth = "solver", 42 - stones
                config = AIConfig(depth, False, mode, "legacy", debut, temp)
                stats["message"] = "Jedi Master"
            elif level == 4:  # Sith
                depth = base_depth + 4
                mode = "parity"
                if (42 - stones) <= 25:
                    mode, depth = "solver", 42 - stones
                config = AIConfig(depth, False, mode, "legacy", debut, temp)
                stats["message"] = "Sith Lord"
            elif level == 5:  # Emperor
                depth = 12
                if stones > 20:
                    depth = 14
                if stones > 30:
                    depth = 16
                config = AIConfig(depth, True, "center", "distance", debut, temp)
                stats["message"] = "Emperor"

        stats["depth"] = config.depth

        # --- ROOT SEARCH ---
        best_col = -1
        best_val = -float("inf")
        alpha = -float("inf")
        beta = float("inf")

        valid_moves = list(self.ops.get_valid_columns(full_mask))

        for col in valid_moves:
            new_pos_opp, new_mask, _ = self.ops.apply_move(p_mask, full_mask, col)

            # Negamax Call
            val = -self.negamax(
                new_pos_opp, new_mask, -beta, -alpha, config.depth, config, -player
            )

            # Legacy Bias
            if config.eval_mode == "parity" and col == 3:
                val += 10

            # Add Noise (Temperature)
            # Noise is added to score but ignored if Score indicates forced win/loss
            noise = 0
            if config.temperature > 0:
                # Do not add noise to guaranteed wins/losses (Magnitude > 500M)
                if abs(val) < (SCORE_WIN_BASE / 2):
                    noise = random.randint(-config.temperature, config.temperature)

            final_score = val + noise
            stats["scores"][col] = final_score

            if final_score > best_val:
                best_val = final_score
                best_col = col

            if final_score > alpha:
                alpha = final_score

        stats["nodes"] = self.nodes_explored

        # Fallback if empty (shouldnt happen)
        if best_col == -1 and valid_moves:
            best_col = random.choice(valid_moves)

        return best_col, stats


# --- UI CLASS ---
class ConsoleUI:
    def __init__(self):
        self.game = Connect4Game()
        self.ai = Connect4AI(self.game)

    def clear_screen(self):
        os.system("cls" if os.name == "nt" else "clear")

    def print_board(self):
        self.clear_screen()
        print(
            Colors.BLUE
            + "\n                CONNECT FOUR ULTIMATE (Customizable)"
            + Colors.RESET
        )
        print("    Column :  1   2   3   4   5   6   7")
        print("            " + "_" * 27)
        for r in range(ROWS):
            line = "            "
            for c in range(COLS):
                val = self.game.board[r][c]
                symbol = "."
                color = Colors.RESET
                if val == PLAYER_HUMAN:
                    symbol, color = "O", Colors.BLUE
                elif val == PLAYER_AI:
                    symbol, color = "X", Colors.RED
                line += f"{color}{symbol:>3}{Colors.RESET} "
            print(line + "\n")
        print("\n")

    def display_feedback(self, col, stats, feedback_enabled):
        if not feedback_enabled:
            return
        print(f"{Colors.CYAN}\n   AI ANALYSIS ({stats['message']}):{Colors.RESET}")
        print(f"   Depth: {stats['depth']} | Nodes: {stats['nodes']}")
        print("\n   Evaluations (Score includes noise if temp > 0):")
        for c, score in stats["scores"].items():
            desc = ""
            if score > SCORE_WIN_BASE / 2:
                desc = f"{Colors.GREEN}(Win){Colors.RESET}"
            elif score < -SCORE_WIN_BASE / 2:
                desc = f"{Colors.RED}(Loss){Colors.RESET}"
            else:
                desc = f"(Eval)"
            print(f"     Col {c+1}: {int(score)} {desc}")
        if col != -1:
            print(f"\n   {Colors.BOLD}DECISION: Column {col+1}{Colors.RESET}")
        input("   Press Enter...")

    def get_human_move(self, p_label, assistant_enabled, debut, n_played, ai_level=5):
        if assistant_enabled:
            print(f"{Colors.YELLOW}   [ASSISTANT] Analyzing board...{Colors.RESET}")
            # Use Emperor (L5) for assistant
            # Pass PLAYER_HUMAN (1) so AI evaluates for human
            _, stats = self.ai.get_best_move(PLAYER_HUMAN, 5, debut, n_played)
            self.display_feedback(-1, stats, True)
            self.print_board()  # Redraw board after feedback interaction

        while True:
            try:
                col_str = input(f"Player {p_label} (1-7): ")
                if not col_str.isdigit():
                    continue
                col = int(col_str) - 1
                if 0 <= col < COLS and self.game.is_valid_move(col):
                    return col
            except:
                pass

    def configure_custom_ai(self, debut):
        print(f"\n{Colors.ORANGE}--- CUSTOM AI SETUP ---{Colors.RESET}")
        try:
            depth = int(input("Search Depth (1-16): "))
            use_tt = input("Use Transposition Table? (y/n): ") == "y"
            print("Eval Modes: 1=Parity (Aggressive), 2=Center (Positional)")
            e_mode = "parity" if input("Choice: ") == "1" else "center"
            temp = int(input("Temperature (Noise 0-2000): "))
            return AIConfig(depth, use_tt, e_mode, "legacy", debut, temp)
        except:
            return AIConfig(6, False, "parity", "legacy", debut, 0)

    def run(self):
        while True:
            self.clear_screen()
            print(
                Colors.BLUE + "\n                CONNECT FOUR ULTIMATE" + Colors.RESET
            )
            print("                 1 : PvP")
            print("                 2 : PvC")
            print("                 3 : CvC")
            print("                 4 : Tournament")
            print(f"                 5 : {Colors.ORANGE}Custom AI Mode{Colors.RESET}")
            print("                 6 : Exit")
            c = input("\n                 Choice : ")
            if c == "1":
                self.pvp()
            elif c == "2":
                self.pvc()
            elif c == "3":
                self.cvc()
            elif c == "4":
                self.run_tournament()
            elif c == "5":
                self.pvc(custom=True)
            elif c == "6":
                break

    def pvp(self):
        self.game.reset()
        turn = 0
        asst = input("Enable AI Assistant? (y/n): ") == "y"
        while True:
            self.print_board()
            p = PLAYER_HUMAN if turn % 2 == 0 else PLAYER_AI
            lbl = 1 if p == PLAYER_HUMAN else 2

            # Pass turn info for assistant
            debut = PLAYER_HUMAN  # Default for PvP assistant logic
            self.game.make_move(self.get_human_move(lbl, asst, debut, turn), p)

            if self.game.check_win(p):
                self.print_board()
                print(f"{Colors.GREEN}P{lbl} WINS!{Colors.RESET}")
                input()
                break
            if self.game.is_full():
                self.print_board()
                print("DRAW")
                input()
                break
            turn += 1

    def pvc(self, custom=False):
        self.clear_screen()
        config = None
        lvl = 5

        debut = PLAYER_HUMAN  # Default

        if custom:
            start = input("1: You start, 2: CPU starts: ")
            debut = PLAYER_HUMAN if start == "1" else PLAYER_AI
            config = self.configure_custom_ai(debut)
            lvl = 6  # Flag for custom
        else:
            print(f" 1: Padawan\n 2: Knight\n 3: Master\n 4: Sith\n 5: Emperor")
            lvl = int(input("Level (1-5): "))
            self.game.reset()
            start = input("1: You start, 2: CPU starts: ")
            debut = PLAYER_HUMAN if start == "1" else PLAYER_AI

        fb = input("Show AI Thinking (y/n)? ") == "y"
        asst = False
        if not custom:
            asst = input("Enable Player Assistant? (y/n): ") == "y"

        self.game.reset()
        curr, n = debut, 0

        while True:
            self.print_board()
            if curr == PLAYER_HUMAN:
                col = self.get_human_move(1, asst, debut, n)
            else:
                print(f"{Colors.RED}Thinking...{Colors.RESET}")
                t0 = time.time()
                col, stats = self.ai.get_best_move(PLAYER_AI, lvl, debut, n, config)
                if time.time() - t0 < 0.5:
                    time.sleep(0.3)
                self.display_feedback(col, stats, fb)

            self.game.make_move(col, curr)
            if self.game.check_win(curr):
                self.print_board()
                print(f"{Colors.BLUE if curr==1 else Colors.RED}WINNER!{Colors.RESET}")
                input()
                break
            if self.game.is_full():
                print("DRAW")
                input()
                break
            curr = -curr
            n += 1

    def cvc(self):
        self.clear_screen()
        print(f" 1: Padawan\n 2: Knight\n 3: Master\n 4: Sith\n 5: Emperor")
        l1 = int(input("AI 1 Level: "))
        l2 = int(input("AI 2 Level: "))
        fb = input("Show Thinking (y/n)? ") == "y"
        self.game.reset()
        curr, n = PLAYER_HUMAN, 0
        while True:
            self.print_board()
            lvl = l1 if curr == PLAYER_HUMAN else l2
            col, stats = self.ai.get_best_move(curr, lvl, PLAYER_HUMAN, n)
            self.display_feedback(col, stats, fb)
            if not fb:
                time.sleep(0.1)
            self.game.make_move(col, curr)
            if self.game.check_win(curr):
                self.print_board()
                print(f"WINNER!")
                input()
                break
            if self.game.is_full():
                print("DRAW")
                break
            curr = -curr
            n += 1

    def run_tournament(self):
        self.clear_screen()
        print("RUNNING TOURNAMENT...")
        lvls = [1, 2, 3, 4, 5]
        res = {l: {l2: "-" for l2 in lvls} for l in lvls}
        for l1 in lvls:
            for l2 in lvls:
                if l1 == l2:
                    continue
                print(f"L{l1} vs L{l2}...", end="")
                sys.stdout.flush()
                self.game.reset()
                curr, n, win = PLAYER_HUMAN, 0, 0
                while True:
                    lvl = l1 if curr == PLAYER_HUMAN else l2
                    col, _ = self.ai.get_best_move(curr, lvl, PLAYER_HUMAN, n)
                    self.game.make_move(col, curr)
                    if self.game.check_win(curr):
                        win = 1 if curr == PLAYER_HUMAN else -1
                        break
                    if self.game.is_full():
                        break
                    curr = -curr
                    n += 1
                res[l1][l2] = "WIN" if win == 1 else "LOSS" if win == -1 else "DRAW"
                print(res[l1][l2])

        print("\n   | " + " | ".join([f"L{l}" for l in lvls]))
        for l1 in lvls:
            row = f"L{l1} | " + " | ".join([f"{res[l1][l2]:^4}" for l2 in lvls])
            print(row)
        input("Press Enter...")


if __name__ == "__main__":
    ui = ConsoleUI()
    ui.run()
