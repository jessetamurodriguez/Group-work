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
# Store the current round and its buttons here.
game = {}
def setup_window(root):
    """Build the window and open the player-count menu."""
    game['root'] = root
    root.title("Cambio")
    root.geometry("730x650")
    root.minsize(620, 590)
    root.configure(bg=FELT)
    title = tk.Label(root, text="CAMBIO", font=("Georgia", 30, "bold"),
                     bg=FELT, fg=GOLD)
    title.pack(pady=(16, 4))
    game['status'] = tk.Label(root, wraplength=560, font=("Arial", 12),
                           bg=FELT, fg=CREAM)
    game['status'].pack(pady=(0, 8))

    game['table'] = tk.Frame(root, bg=FELT)
    game['table'].pack(pady=5)

    game['piles'] = tk.Label(root, font=("Arial", 12, "bold"), bg=FELT, fg=GOLD)
    game['piles'].pack(pady=8)
    game['actions'] = tk.Frame(root, bg=FELT)
    game['actions'].pack(pady=6)
    controls = tk.Frame(root, bg=FELT)
    controls.pack(pady=8)
    for label, command in (("Rules", show_rules), ("Scores", show_scores),
                           ("End round", end_early), ("Quit", root.destroy)):
        tk.Button(controls, text=label, command=command, width=10).pack(
            side="left", padx=5
        )
    tk.Label(root, text=POWER_LEGEND, bg=FELT, fg=CREAM,
             font=("Arial", 10), justify="center").pack(side="bottom", pady=12)
    choose_players()
def choose_players():
    """Clear the table and offer a choice of two, three, or four players."""
    for panel in game['table'].winfo_children():
        panel.destroy()
    game['hands_ui'] = []
    game['phase'] = "choose players"
    game['player'] = 0
    game['caller'] = None
    game['deck'] = []
    game['discard'] = []
    game['drawn'] = None
    game['power'] = None
    game['points'] = None
    render()
def build_hands(count):
    """Create a four-card panel for each player."""
    for player in range(count):
        panel = tk.LabelFrame(game['table'], text=f"Player {player + 1}", bg=PANEL,
                              fg=CREAM, padx=12, pady=5,
                              font=("Arial", 12, "bold"))
        panel.grid(row=player // 2, column=player % 2, padx=12, pady=4)
        cards = []
        for slot in range(4):
            button = tk.Button(
                panel, width=8, height=1, font=("Arial", 13, "bold"),
                command=lambda p=player, s=slot: select_card(p, s),
            )
            button.grid(row=slot // 2, column=slot % 2, padx=4, pady=4)
            cards.append(button)
        game['hands_ui'].append(cards)
def new_round(count):
    """Deal four cards each and begin the private setup peeks."""
    game['deck'] = make_deck()
    game['hands'] = [[game['deck'].pop() for slot in range(4)] for player in range(count)]
    game['discard'] = []
    game['player'] = 0
    game['caller'] = None
    game['drawn'] = None
    game['power'] = None
    game['selected'] = None
    game['points'] = None
    game['phase'] = "setup pass"
    build_hands(count)
    render()
def render():
    """Update the cards, instructions, and buttons for the current phase."""
    player = game['player'] + 1
    messages = {
        "choose players": "How many players are playing?",
        "setup pass": f"Pass to Player {player} for the starting peek.",
        "setup peek": f"Player {player}, memorize cards 1 and 2.",
        "turn pass": f"Pass to Player {player}.",
        "turn": f"Player {player}, choose an available pile.",
        "drawn": "Choose one of your cards to replace, or discard your draw.",
        "finished": "Round complete. Choose Scores to see the result.",
    }
    caption = power_message() if game['phase'] == "power" else messages[game['phase']]
    if game['caller'] is not None and game['phase'] != "finished":
        caption += f"  Player {game['caller'] + 1} called Cambio. This is your last turn."
    game['status'].config(text=caption)
    render_cards()
    top = card_text(game['discard'][-1]) if game['discard'] else "Empty"
    drawn = card_text(game['drawn']) if game['drawn'] is not None else "—"
    piles = f"Deck: {len(game['deck'])}   |   Discard: {top}   |   Drawn: {drawn}"
    game['piles'].config(text="" if game['phase'] == "choose players" else piles)
    for button in game['actions'].winfo_children():
        button.destroy()
    if game['phase'] == "choose players":
        for count in (2, 3, 4):
            action(f"{count} players", lambda n=count: new_round(n))
    elif game['phase'] == "setup pass":
        action("Show my cards", show_setup)
    elif game['phase'] == "setup peek":
        action("Hide cards", hide_setup)
    elif game['phase'] == "turn pass":
        action("Ready", start_turn)
    elif game['phase'] == "turn":
        if game['deck']:
            action("Draw from deck", lambda: draw_card("deck"))
        if game['discard']:
            action("Take from discard", lambda: draw_card("discard"))
        if game['caller'] is None:
            action("Call Cambio", call_cambio)
    elif game['phase'] == "drawn":
        action("Discard draw", discard_draw)
    elif game['phase'] == "power":
        action("Skip power", finish_turn)
    else:
        action("Play again", choose_players)
def render_cards():
    """Reveal only the cards allowed by the current state."""
    for player, buttons in enumerate(game['hands_ui']):
        for slot, button in enumerate(buttons):
            card = game['hands'][player][slot]
            reveal = game['phase'] == "finished" or (
                game['phase'] == "setup peek" and player == game['player'] and slot < 2
            )
            selected = game['phase'] == "power" and game['selected'] == slot and player == game['player']
            enabled = can_select(player)
            color = "#a12532" if reveal and card[1] in ("♦", "♥") else "#172727"
            button.config(
                text=card_text(card) if reveal else f"Card {slot + 1}",
                bg=GOLD if selected else CREAM,
                disabledforeground=color, fg=color,
                state="normal" if enabled else "disabled",
            )
def can_select(player):
    """Check which player's cards can be clicked in the current phase."""
    own = player == game['player']
    if game['phase'] == "drawn":
        return own
    if game['phase'] != "power":
        return False
    if game['power'] == "peek":
        return own
    if game['power'] == "spy":
        return not own
    return own if game['selected'] is None else not own
def power_message():
    """Describe which card the player should select for a power."""
    if game['power'] == "peek":
        return "Peek at one of your cards."
    if game['power'] == "spy":
        return "Peek at one of your opponent’s cards."
    if game['selected'] is None:
        return "Select one of your cards for the swap."
    return "Select one of your opponent’s cards."
def action(text, command):
    """Add a primary button beneath the card piles."""
    tk.Button(game['actions'], text=text, command=command, bg=GOLD, fg="#172727",
              font=("Arial", 11, "bold"), padx=12, pady=6).pack(side="left", padx=5)
def show_setup():
    """Show the current player's starting cards."""
    game['phase'] = "setup peek"
    render()
def hide_setup():
    """Hide the current cards and pass to the next player."""
    game['player'] = (game['player'] + 1) % len(game['hands'])
    game['phase'] = "turn pass" if game['player'] == 0 else "setup pass"
    render()
def start_turn():
    """Open the active player's turn after the privacy screen."""
    game['phase'] = "turn"
    render()
def draw_card(source):
    """Take the top card from the chosen pile and remember its source."""
    pile = game['deck'] if source == "deck" else game['discard']
    if game['phase'] != "turn" or not pile:
        return
    game['drawn_from'] = source
    game['drawn'] = pile.pop()
    game['phase'] = "drawn"
    render()
def discard_draw():
    """Discard the drawn card and open its power when it has one."""
    rank, _ = game['drawn']
    game['discard'].append(game['drawn'])
    game['drawn'] = None
    game['power'] = POWERS.get(rank) if game['drawn_from'] == "deck" else None
    if game['power'] is None:
        finish_turn()
    else:
        game['phase'] = "power"
        render()
def select_card(player, slot):
    """Replace, peek at, or swap a card based on the active action."""
    if not can_select(player):
        return
    hand = game['hands'][player]
    if game['phase'] == "drawn":
        game['discard'].append(hand[slot])
        hand[slot] = game['drawn']
        game['drawn'] = None
        finish_turn()
    elif game['power'] in ("peek", "spy"):
        messagebox.showinfo("Private peek", card_text(hand[slot]), parent=game['root'])
        finish_turn()
    elif game['selected'] is None:
        game['selected'] = slot
        render()
    else:
        swap_cards(player, slot)
def swap_cards(player, slot):
    """Exchange the two selected cards without revealing them."""
    own_hand = game['hands'][game['player']]
    other_hand = game['hands'][player]
    own_hand[game['selected']], other_hand[slot] = other_hand[slot], own_hand[game['selected']]
    finish_turn()
def call_cambio():
    """Pass to the next player so everyone else gets a final turn."""
    game['caller'] = game['player']
    game['player'] = (game['player'] + 1) % len(game['hands'])
    game['phase'] = "turn pass"
    render()
def finish_turn():
    """Continue clockwise or score when the last turn is complete."""
    game['power'] = None
    game['selected'] = None
    next_player = (game['player'] + 1) % len(game['hands'])
    if next_player == game['caller'] or (game['caller'] is None and not game['deck']):
        finish_round()
    else:
        game['player'] = next_player
        game['phase'] = "turn pass"
        render()
def end_early():
    """Confirm before revealing the current hands and scoring them."""
    if game['phase'] == "choose players":
        return
    if game['phase'] == "finished":
        show_scores()
    elif messagebox.askyesno("End round", "Reveal all hands and score now?",
                             parent=game['root']):
        if game['drawn'] is not None:
            game['discard'].append(game['drawn'])
            game['drawn'] = None
        finish_round()
def finish_round():
    """Reveal all hands, save the result, and show the winner."""
    game['points'] = [hand_score(hand) for hand in game['hands']]
    game['phase'] = "finished"
    render()
    result = result_text()
    try:
        with SCORES.open("a", encoding="utf-8") as file:
            file.write(result.replace("\n", " | ") + "\n")
    except OSError:
        messagebox.showwarning("Score file", "Could not save this round to scores.txt.",
                               parent=game['root'])
    show_scores()
def result_text():
    """Format the final scores and apply the Cambio tie rule."""
    lowest = min(game['points'])
    winners = [i for i, score in enumerate(game['points']) if score == lowest]
    if len(winners) > 1 and game['caller'] in winners:
        winners.remove(game['caller'])
    names = ", ".join(f"Player {i + 1}" for i in winners)
    outcome = f"{names} wins!" if len(winners) == 1 else f"Tie: {names}."
    scores = [f"Player {i}: {score}" for i, score in enumerate(game['points'], 1)]
    return "\n".join(scores + [outcome])
def show_scores():
    """Display the current result and any recent saved rounds."""
    result = result_text() if game['points'] is not None else "Current scores are hidden."
    try:
        with SCORES.open(encoding="utf-8") as file:
            previous = file.read().splitlines()[-5:]
    except FileNotFoundError:
        previous = []
    except (OSError, UnicodeError):
        previous = ["Saved scores could not be read."]
    if previous:
        result += "\n\nRecent saved rounds\n" + "\n".join(previous)
    messagebox.showinfo("Scores", result, parent=game['root'])
def show_rules():
    """Open the in-game rules and instructions."""
    messagebox.showinfo("How to play Cambio", RULES, parent=game['root'])
root = tk.Tk()
setup_window(root)
root.mainloop()