# By submitting this assignment, I agree to the following:
# "Aggies do not lie, cheat, or steal, or tolerate those who do."
# "I have not given or received any unauthorized aid on this assignment."
#
# Names: Amber Perez, Yulian Villarreal, Jesse Rodriguez, Jose Godoy
# Section: M02
# Assignment: Lab 13 (team)
# Date: 12/02/2026

"""Play pass-and-play Cambio with two to four players."""

import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox


SUITS = ("♣", "♦", "♥", "♠")
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
POINTS = dict(zip(RANKS, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, -2)))
POWERS = {"7": "peek", "8": "peek", "9": "spy", "10": "spy",
          "J": "swap", "Q": "swap"}
SCORES = Path(__file__).with_name("scores.txt")
FELT = "#0C4B36"
PANEL = "#20483d"
CREAM = "#ffffff"
GOLD = "#B9AE0D"
POWER_LEGEND = (
    "7/8: Peek at your card     |    9/10: Peek at another player's card\n"
    "J or Q: Blind swap with another player    |     K = -2 points"
)
RULES = (
    "The lowest score wins. Each player gets four face-down cards. "
    "At setup, each player privately sees cards 1 and 2 once.\n\n"
    "On your turn, draw from the deck or take the top card from the discard "
    "pile when one is available. Click one of your cards to replace it and "
    "discard your old card, or discard the card you drew. Can not use a power from a discarded card. You can skip a power.\n\n"
    + POWER_LEGEND + "\n\n"
    "Call Cambio at the start of your turn to give every other player one last "
    "turn. If the caller ties for the lowest score, the other tied players win. "
    "If the deck runs out before anyone calls Cambio, the round ends. "
    "During final turns, use the discard pile if the deck is empty.\n\n"
    "Aces = 1. Number cards = face value. J = 11 and Q = 12. All kings = -2. "
    "Scores are revealed after the round. End round reveals and scores "
    "all current hands immediately."
)
def make_deck():
    """Build and shuffle a 52-card deck."""
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck
def card_text(card):
    """Format a card for display."""
    rank, suit = card
    return f"{rank} {suit}".strip()
def hand_score(hand):
    """Add the point values of the cards in one hand."""
    total = 0
    for rank, _ in hand:
        total += POINTS[rank]
    return total
class Cambio:
    """Manage a round and its Tkinter controls."""
    def __init__(self, root):
        """Build the window and open the player-count menu."""
        self.root = root
        root.title("Cambio")
        root.geometry("730x650")
        root.minsize(620, 590)
        root.configure(bg=FELT)
        title = tk.Label(root, text="CAMBIO", font=("Georgia", 30, "bold"),
                         bg=FELT, fg=GOLD)
        title.pack(pady=(16, 4))
        self.status = tk.Label(root, wraplength=560, font=("Arial", 12),
                               bg=FELT, fg=CREAM)
        self.status.pack(pady=(0, 8))

        self.table = tk.Frame(root, bg=FELT)
        self.table.pack(pady=5)

        self.piles = tk.Label(root, font=("Arial", 12, "bold"), bg=FELT, fg=GOLD)
        self.piles.pack(pady=8)
        self.actions = tk.Frame(root, bg=FELT)
        self.actions.pack(pady=6)
        controls = tk.Frame(root, bg=FELT)
        controls.pack(pady=8)
        for label, command in (("Rules", self.show_rules), ("Scores", self.show_scores),
                               ("End round", self.end_early), ("Quit", root.destroy)):
            tk.Button(controls, text=label, command=command, width=10).pack(
                side="left", padx=5
            )
        tk.Label(root, text=POWER_LEGEND, bg=FELT, fg=CREAM,
                 font=("Arial", 10), justify="center").pack(side="bottom", pady=12)
        self.choose_players()
    def choose_players(self):
        """Clear the table and offer a choice of two, three, or four players."""
        for panel in self.table.winfo_children():
            panel.destroy()
        self.hands_ui = []
        self.phase = "choose players"
        self.player = 0
        self.caller = None
        self.deck = []
        self.discard = []
        self.drawn = None
        self.power = None
        self.points = None
        self.render()

    def build_hands(self, count):
        """Create a four-card panel for each player."""
        for player in range(count):
            panel = tk.LabelFrame(self.table, text=f"Player {player + 1}", bg=PANEL,
                                  fg=CREAM, padx=12, pady=5,
                                  font=("Arial", 12, "bold"))
            panel.grid(row=player // 2, column=player % 2, padx=12, pady=4)
            cards = []
            for slot in range(4):
                button = tk.Button(
                    panel, width=8, height=1, font=("Arial", 13, "bold"),
                    command=lambda p=player, s=slot: self.select_card(p, s),
                )
                button.grid(row=slot // 2, column=slot % 2, padx=4, pady=4)
                cards.append(button)
            self.hands_ui.append(cards)
    def new_round(self, count):
        """Deal four cards each and begin the private setup peeks."""
        self.deck = make_deck()
        self.hands = [[self.deck.pop() for slot in range(4)] for player in range(count)]
        self.discard = []
        self.player = 0
        self.caller = None
        self.drawn = None
        self.power = None
        self.selected = None
        self.points = None
        self.phase = "setup pass"
        self.build_hands(count)
        self.render()
    def render(self):
        """Update the cards, instructions, and buttons for the current phase."""
        player = self.player + 1
        messages = {
            "choose players": "How many players are playing?",
            "setup pass": f"Pass to Player {player} for the starting peek.",
            "setup peek": f"Player {player}, memorize cards 1 and 2.",
            "turn pass": f"Pass to Player {player}.",
            "turn": f"Player {player}, choose an available pile.",
            "drawn": "Choose one of your cards to replace, or discard your draw.",
            "finished": "Round complete. Choose Scores to see the result.",
        }
        caption = self.power_message() if self.phase == "power" else messages[self.phase]
        if self.caller is not None and self.phase != "finished":
            caption += f"  Player {self.caller + 1} called Cambio. This is your last turn."
        self.status.config(text=caption)
        self.render_cards()
        top = card_text(self.discard[-1]) if self.discard else "Empty"
        drawn = card_text(self.drawn) if self.drawn is not None else "—"
        piles = f"Deck: {len(self.deck)}   |   Discard: {top}   |   Drawn: {drawn}"
        self.piles.config(text="" if self.phase == "choose players" else piles)
        for button in self.actions.winfo_children():
            button.destroy()
        if self.phase == "choose players":
            for count in (2, 3, 4):
                self.action(f"{count} players", lambda n=count: self.new_round(n))
        elif self.phase == "setup pass":
            self.action("Show my cards", self.show_setup)
        elif self.phase == "setup peek":
            self.action("Hide cards", self.hide_setup)
        elif self.phase == "turn pass":
            self.action("Ready", self.start_turn)
        elif self.phase == "turn":
            if self.deck:
                self.action("Draw from deck", lambda: self.draw_card("deck"))
            if self.discard:
                self.action("Take from discard", lambda: self.draw_card("discard"))
            if self.caller is None:
                self.action("Call Cambio", self.call_cambio)
        elif self.phase == "drawn":
            self.action("Discard draw", self.discard_draw)
        elif self.phase == "power":
            self.action("Skip power", self.finish_turn)
        else:
            self.action("Play again", self.choose_players)
    def render_cards(self):
        """Reveal only the cards allowed by the current state."""
        for player, buttons in enumerate(self.hands_ui):
            for slot, button in enumerate(buttons):
                card = self.hands[player][slot]
                reveal = self.phase == "finished" or (
                    self.phase == "setup peek" and player == self.player and slot < 2
                )
                selected = self.phase == "power" and self.selected == slot and player == self.player
                enabled = self.can_select(player)
                color = "#a12532" if reveal and card[1] in ("♦", "♥") else "#172727"
                button.config(
                    text=card_text(card) if reveal else f"Card {slot + 1}",
                    bg=GOLD if selected else CREAM,
                    disabledforeground=color, fg=color,
                    state="normal" if enabled else "disabled",
                )
    def can_select(self, player):
        """Check which player's cards can be clicked in the current phase."""
        own = player == self.player
        if self.phase == "drawn":
            return own
        if self.phase != "power":
            return False
        if self.power == "peek":
            return own
        if self.power == "spy":
            return not own
        return own if self.selected is None else not own
    def power_message(self):
        """Describe which card the player should select for a power."""
        if self.power == "peek":
            return "Peek at one of your cards."
        if self.power == "spy":
            return "Peek at one of your opponent’s cards."
        if self.selected is None:
            return "Select one of your cards for the swap."
        return "Select one of your opponent’s cards."
    def action(self, text, command):
        """Add a primary button beneath the card piles."""
        tk.Button(self.actions, text=text, command=command, bg=GOLD, fg="#172727",
                  font=("Arial", 11, "bold"), padx=12, pady=6).pack(side="left", padx=5)
    def show_setup(self):
        """Show the current player's starting cards."""
        self.phase = "setup peek"
        self.render()
    def hide_setup(self):
        """Hide the current cards and pass to the next player."""
        self.player = (self.player + 1) % len(self.hands)
        self.phase = "turn pass" if self.player == 0 else "setup pass"
        self.render()
    def start_turn(self):
        """Open the active player's turn after the privacy screen."""
        self.phase = "turn"
        self.render()
    def draw_card(self, source):
        """Take the top card from the chosen pile and remember its source."""
        pile = self.deck if source == "deck" else self.discard
        if self.phase != "turn" or not pile:
            return
        self.drawn_from = source
        self.drawn = pile.pop()
        self.phase = "drawn"
        self.render()
    def discard_draw(self):
        """Discard the drawn card and open its power when it has one."""
        rank, _ = self.drawn
        self.discard.append(self.drawn)
        self.drawn = None
        self.power = POWERS.get(rank) if self.drawn_from == "deck" else None
        if self.power is None:
            self.finish_turn()
        else:
            self.phase = "power"
            self.render()
    def select_card(self, player, slot):
        """Replace, peek at, or swap a card based on the active action."""
        if not self.can_select(player):
            return
        hand = self.hands[player]
        if self.phase == "drawn":
            self.discard.append(hand[slot])
            hand[slot] = self.drawn
            self.drawn = None
            self.finish_turn()
        elif self.power in ("peek", "spy"):
            messagebox.showinfo("Private peek", card_text(hand[slot]), parent=self.root)
            self.finish_turn()
        elif self.selected is None:
            self.selected = slot
            self.render()
        else:
            self.swap_cards(player, slot)
    def swap_cards(self, player, slot):
        """Exchange the two selected cards without revealing them."""
        own_hand = self.hands[self.player]
        other_hand = self.hands[player]
        own_hand[self.selected], other_hand[slot] = other_hand[slot], own_hand[self.selected]
        self.finish_turn()
    def call_cambio(self):
        """Pass to the next player so everyone else gets a final turn."""
        self.caller = self.player
        self.player = (self.player + 1) % len(self.hands)
        self.phase = "turn pass"
        self.render()
    def finish_turn(self):
        """Continue clockwise or score when the last turn is complete."""
        self.power = None
        self.selected = None
        next_player = (self.player + 1) % len(self.hands)
        if next_player == self.caller or (self.caller is None and not self.deck):
            self.finish_round()
        else:
            self.player = next_player
            self.phase = "turn pass"
            self.render()
    def end_early(self):
        """Confirm before revealing the current hands and scoring them."""
        if self.phase == "choose players":
            return
        if self.phase == "finished":
            self.show_scores()
        elif messagebox.askyesno("End round", "Reveal all hands and score now?",
                                 parent=self.root):
            if self.drawn is not None:
                self.discard.append(self.drawn)
                self.drawn = None
            self.finish_round()
    def finish_round(self):
        """Reveal all hands, save the result, and show the winner."""
        self.points = [hand_score(hand) for hand in self.hands]
        self.phase = "finished"
        self.render()
        result = self.result_text()
        try:
            with SCORES.open("a", encoding="utf-8") as file:
                file.write(result.replace("\n", " | ") + "\n")
        except OSError:
            messagebox.showwarning("Score file", "Could not save this round to scores.txt.",
                                   parent=self.root)
        self.show_scores()
    def result_text(self):
        """Format the final scores and apply the Cambio tie rule."""
        lowest = min(self.points)
        winners = [i for i, score in enumerate(self.points) if score == lowest]
        if len(winners) > 1 and self.caller in winners:
            winners.remove(self.caller)
        names = ", ".join(f"Player {i + 1}" for i in winners)
        outcome = f"{names} wins!" if len(winners) == 1 else f"Tie: {names}."
        scores = [f"Player {i}: {score}" for i, score in enumerate(self.points, 1)]
        return "\n".join(scores + [outcome])
    def show_scores(self):
        """Display the current result and any recent saved rounds."""
        result = self.result_text() if self.points is not None else "Current scores are hidden."
        try:
            with SCORES.open(encoding="utf-8") as file:
                previous = file.read().splitlines()[-5:]
        except FileNotFoundError:
            previous = []
        except (OSError, UnicodeError):
            previous = ["Saved scores could not be read."]
        if previous:
            result += "\n\nRecent saved rounds\n" + "\n".join(previous)
        messagebox.showinfo("Scores", result, parent=self.root)
    def show_rules(self):
        """Open the in-game rules and instructions."""
        messagebox.showinfo("How to play Cambio", RULES, parent=self.root)

root = tk.Tk()
Cambio(root)
root.mainloop()
