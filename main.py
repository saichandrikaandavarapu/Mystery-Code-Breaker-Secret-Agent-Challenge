"""Mystery Code Breaker - Secret Agent Challenge"""
import random
import tkinter as tk

# ---------- Colours and fonts (change these to restyle the game) ----------
BACKGROUND = "#0d0618"   # purple-black
PANEL = "#1d0f33"        # dark purple
PURPLE = "#b026ff"       # neon purple
BLUE = "#00d4ff"         # neon blue
WHITE = "#ffffff"
FONT = "Segoe UI"


# ---------- Game logic classes ----------
class Player:
    """Stores the agent's name and score."""

    def __init__(self, name):
        self.__name = name       # private attribute
        self.__score = 0         # private attribute

    def get_name(self):          # getter
        return self.__name

    def get_score(self):         # getter
        return self.__score

    def add_points(self, points):    # controlled setter
        if points > 0:
            self.__score += points


class CodeGenerator:
    """Creates random secret codes."""

    def generate(self, length):
        code = ""
        for i in range(length):
            code += str(random.randint(0, 9))
        return code              # a string, so "07" keeps its zero


class Level:
    """Parent class: everything the three levels have in common."""

    def __init__(self, number, title, digits, points, generator):
        self.number = number
        self.title = title
        self.digits = digits
        self.points = points
        self.__code = generator.generate(digits)   # private secret
        self.__attempts_left = 5

    def get_attempts_left(self):
        return self.__attempts_left

    def reveal_code(self):
        return self.__code

    def is_valid(self, guess):
        # Only the digits 0-9, and exactly the right length
        return (len(guess) == self.digits
                and all(character in "0123456789" for character in guess))

    def check_guess(self, guess):
        """Uses one attempt and returns 'correct', 'high' or 'low'."""
        self.__attempts_left -= 1
        if int(guess) == int(self.__code):
            return "correct"
        if int(guess) > int(self.__code):
            return "high"
        return "low"

    def calculate_reward(self):
        # Bonus of 10 points for every unused attempt
        return self.points + 10 * self.__attempts_left

    def count_right_place(self, guess):
        count = 0
        for secret_digit, guess_digit in zip(self.__code, guess):
            if secret_digit == guess_digit:
                count += 1
        return count

    def count_wrong_place(self, guess):
        common = 0
        for digit in "0123456789":
            common += min(self.__code.count(digit), guess.count(digit))
        return common - self.count_right_place(guess)

    def get_hint(self, guess):
        # Every child class must write its own version
        raise NotImplementedError


class EasyLevel(Level):
    def __init__(self, generator):
        super().__init__(1, "Beginner", 2, 100, generator)

    def get_hint(self, guess):
        code = self.reveal_code()
        kind = "even" if int(code) % 2 == 0 else "odd"
        return f"The first digit is {code[0]}. The code is an {kind} number."


class MediumLevel(Level):
    def __init__(self, generator):
        super().__init__(2, "Intermediate", 3, 200, generator)

    def get_hint(self, guess):
        total = sum(int(digit) for digit in self.reveal_code())
        return (f"Digits in the right place: {self.count_right_place(guess)}. "
                f"All secret digits add up to {total}.")


class HardLevel(Level):
    def __init__(self, generator):
        super().__init__(3, "Expert", 4, 300, generator)

    def get_hint(self, guess):
        # Harder: no digit or sum is revealed
        return (f"Right place: {self.count_right_place(guess)}. "
                f"Right digit, wrong place: {self.count_wrong_place(guess)}.")


# ---------- Game controller and screens ----------
class MysteryCodeBreaker:
    def __init__(self, root):
        self.root = root
        self.root.title("Mystery Code Breaker - Secret Agent Challenge")
        self.root.geometry("660x680")
        self.root.configure(bg=BACKGROUND)
        self.generator = CodeGenerator()
        self.level_classes = [EasyLevel, MediumLevel, HardLevel]
        self.show_welcome()

    # --- Helper methods (avoid repeating widget code) ---
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_label(self, text, size=12, colour=WHITE):
        label = tk.Label(self.root, text=text, font=(FONT, size, "bold"),
                         fg=colour, bg=BACKGROUND, wraplength=600)
        label.pack(pady=7)
        return label

    def make_button(self, text, command, colour=PURPLE, parent=None):
        button = tk.Button(parent or self.root, text=text, command=command,
                           font=(FONT, 12, "bold"), bg=colour, fg=BACKGROUND,
                           activebackground=WHITE, relief="flat",
                           cursor="hand2", width=18, pady=6)
        button.pack(pady=6)
        return button

    def make_entry(self, action):
        entry = tk.Entry(self.root, font=(FONT, 20), justify="center",
                         width=16, bg=PANEL, fg=WHITE, insertbackground=BLUE,
                         relief="flat", highlightthickness=2,
                         highlightbackground=PURPLE, highlightcolor=BLUE)
        entry.pack(pady=10, ipady=5)
        entry.bind("<Return>", lambda event: action())  # Enter key works too
        entry.focus()
        return entry

    def make_end_buttons(self):
        self.make_button("Restart Game", self.show_welcome, BLUE)
        self.make_button("Exit", self.root.destroy)

    # --- Screens ---
    def show_welcome(self):
        self.clear_screen()
        self.make_label("MYSTERY CODE BREAKER", 26, PURPLE)
        self.make_label("Secret Agent Challenge", 16, BLUE)
        self.make_label("Agent, three security locks protect a secret mission.\n"
                        "Crack each code within 5 attempts.")
        self.make_label("Enter your agent name:")
        self.name_entry = self.make_entry(self.start_game)
        self.message = self.make_label("", colour=BLUE)
        self.make_button("Start Mission", self.start_game)
        self.make_button("Exit", self.root.destroy, BLUE)

    def start_game(self):
        name = self.name_entry.get().strip()
        if name == "" or len(name) > 20:
            self.message.config(text="Enter a name of 1 to 20 characters.")
            return
        self.player = Player(name)   # a new player starts with score 0
        self.start_level(0)

    def start_level(self, index):
        self.level_index = index
        # Create an EasyLevel, MediumLevel or HardLevel object
        self.level = self.level_classes[index](self.generator)
        self.show_level()

    def show_progress(self):
        bar = tk.Frame(self.root, bg=BACKGROUND)
        bar.pack(pady=10)
        for i in range(3):
            if i < self.level_index:
                text, colour = f"Level {i + 1}: cleared", BLUE
            elif i == self.level_index:
                text, colour = f"Level {i + 1}: active", PURPLE
            else:
                text, colour = f"Level {i + 1}: locked", PANEL
            tk.Label(bar, text=text, bg=colour, font=(FONT, 10, "bold"),
                     fg=WHITE if colour == PANEL else BACKGROUND,
                     width=18, pady=5).pack(side="left", padx=3)

    def show_level(self):
        self.clear_screen()
        level = self.level
        self.show_progress()
        self.make_label(f"Level {level.number}: {level.title}", 22, PURPLE)
        self.make_label(f"Agent {self.player.get_name()}, "
                        f"enter the {level.digits}-digit code.")
        self.status = self.make_label("", 14, BLUE)
        self.update_status()
        self.guess_entry = self.make_entry(self.submit_guess)
        self.make_button("Crack Code", self.submit_guess)
        self.message = self.make_label("Waiting for your first guess.")
        self.hint = self.make_label("", colour=BLUE)
        self.make_end_buttons()

    def update_status(self):
        self.status.config(text=f"Score: {self.player.get_score()}     "
                           f"Attempts left: {self.level.get_attempts_left()}")

    def submit_guess(self):
        guess = self.guess_entry.get().strip()
        if not self.level.is_valid(guess):   # does not cost an attempt
            self.message.config(
                text=f"Type exactly {self.level.digits} digits (0-9).")
            return

        result = self.level.check_guess(guess)
        if result == "correct":
            reward = self.level.calculate_reward()
            self.player.add_points(reward)
            if self.level_index == 2:
                self.show_win()
            else:
                self.show_level_complete(reward)
        elif self.level.get_attempts_left() == 0:
            self.show_game_over()
        else:
            self.message.config(text=f"{guess} is too {result}!")
            # Polymorphism: same call, different hint for each level
            self.hint.config(text=self.level.get_hint(guess))
            self.update_status()
            self.guess_entry.delete(0, tk.END)

    def show_level_complete(self, reward):
        self.clear_screen()
        self.show_progress()
        self.make_label("ACCESS GRANTED", 28, BLUE)
        self.make_label(f"Code {self.level.reveal_code()} cracked! "
                        f"You earned {reward} points.", 14)
        self.make_label(f"Total score: {self.player.get_score()}", 14, PURPLE)
        self.make_button("Next Level",
                         lambda: self.start_level(self.level_index + 1))
        self.make_end_buttons()

    def show_win(self):
        self.clear_screen()
        self.make_label("MISSION ACCOMPLISHED", 26, BLUE)
        self.make_label(f"Congratulations, Agent {self.player.get_name()}!\n"
                        "You unlocked the secret mission.", 15)
        self.make_label(f"Final score: {self.player.get_score()}", 22, PURPLE)
        self.make_end_buttons()

    def show_game_over(self):
        self.clear_screen()
        self.make_label("GAME OVER", 30, PURPLE)
        self.make_label(f"The secret code was {self.level.reveal_code()}.", 15)
        self.make_label(f"Final score: {self.player.get_score()}", 18, BLUE)
        self.make_end_buttons()


# ---------- Program starts here ----------
if __name__ == "__main__":
    window = tk.Tk()
    app = MysteryCodeBreaker(window)
    window.mainloop()
