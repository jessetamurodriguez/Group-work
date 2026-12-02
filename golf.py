# By submitting this assignment, I agree to the following:
# "Aggies do not lie, cheat, or steal, or tolerate those who do."
# "I have not given or received any unauthorized aid on this assignment."
#
# Name: Amber Perez
#Yulian
#Jesse
#Jose
# Section: MO2
# Assignment: Lab 1
# Date: 11/18/2026

from tkinter import *
import random


root = Tk()
root.title ('Card Deck')
root.geometry("900x500")
root.configure(bg="green")

try:
    icon = PhotoImage(file = 'icon.png')
    root.iconphoto(True,icon)
except Exception:
    pass

#Shuffle function
def shuffle():
    suits = ["diamonds", "clubs", "hearts", "spades"]
    values = range(2, 15) #maybe 0-10 for golf?

    global deck
    deck = []
    for suit in suits:
        for value in values:
            deck.append(f'{value}_of_{suit}')

    # Create players
    global dealer, player
    dealer = []
    player = []
    # Grab random card for dealer
    card = random.choice(deck)
    deck.remove(card)
    #Give to dealer - maybe change to player later
    dealer.append(card)
    #Output card
    dealerlabel.config(text= card)

    
   # Grab random card for player
    card = random.choice(deck)
    deck.remove(card)
    #Give to player - maybe change to player later
    player.append(card)
    #Output card
    playerlabel.config(text= card)

def deal_cards():
    try:
        card = random.choice(deck)
        deck.remove(card)
       #Give to dealer - maybe change to player later
        dealer.append(card)
        #Output card
        dealerlabel.config(text= card)

        # Grab random card for player
        card = random.choice(deck)
        deck.remove(card)
        #Give to player - maybe change to player later
        player.append(card)
        #Output card
        playerlabel.config(text= card)
        root.title(f'{len(deck)}')
    except:
        pass


# Create Frames for cards
myframe = Frame(root, bg="green")
myframe.pack(pady= 20)

dealerframe = LabelFrame(myframe ,text = "Dealer", bd = 0 )
dealerframe.grid(row = 0, column = 0, padx = 20, ipadx= 20)

playerframe= LabelFrame(myframe, text= "player", bd  = 0)
playerframe.grid(row = 0, column =1, ipadx= 20)

# Put cards in frames
dealerlabel = Label(dealerframe, text = "")
dealerlabel.pack(pady = 20)

playerlabel = Label(dealerframe, text = "")
playerlabel.pack(pady = 20)

# create buttons
shuffle_button = Button(root, text = "Shuffle", command = shuffle)
shuffle_button.pack(pady = 20)

card_button = Button(root, text = "Get Cards", command = deal_cards)
card_button.pack(pady = 20)

root.title (f'Codemy.com - {len(deck)} Cards left')




root.mainloop()