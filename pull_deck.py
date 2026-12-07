import random
from cartes import *
from synergy import *
import time
from PySide6.QtWidgets import QInputDialog

def boost_elixir(deck, setting, collection):
    elixir_dict = {}
    total = deck.elixir_sum()
    total_goal = setting.m_elixir * 8
    nb_cards = len(deck.deck)
    left = total_goal - total
    accuracy = 0.5
    remaining = (8 - nb_cards)
    if remaining == 0:
        return {}
    avg_left = left / remaining
    if avg_left <= 0:
        goal = 1
    else:
        goal = avg_left
    if nb_cards == 0:
        return {}
    for carte in collection.collection:
        ecart = abs(goal - carte.elixir)
        elixir_dict[carte.nom] = max(0.1, 1 + (1 + accuracy) * (((nb_cards + 2) / 8) * (2 / (ecart + 1 + accuracy * 1.05) - 1)))
    return elixir_dict

def apply_elixir_boost(collection, elixir_dict):
    if not elixir_dict == {}:
        for carte in collection.collection:
            carte.final_ratio *= elixir_dict[carte.nom]
    return

def delete_elixir_boost(collection, elixir_dict):
    if not elixir_dict == {}:
        for carte in collection.collection:
            carte.final_ratio = carte.final_ratio / elixir_dict[carte.nom]
    return

def boost_under_estm_cards(collection):
    avg = collection.avg_score()
    for card in collection.collection:
        gap = avg - card.ratio
        if gap > 0:
            card.final_ratio += gap / 1.25

def boost_all(synergies, carte, deck, collection, setting, elixir_dict, triplet_list):
    synergies.pull_boost(carte)
    triplet_list = TRIPLETS.boost_triplets(deck, collection, triplet_list)
    delete_elixir_boost(collection, elixir_dict)
    elixir_dict = boost_elixir(deck, setting, collection)
    apply_elixir_boost(collection, elixir_dict)
    return elixir_dict, triplet_list

def tirage_aleatoire(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    triplet_list = set()
    while not deck.plein():
        carte = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        deck.ajoute_carte(carte)
        if (deck.is_card_in_deck(carte.nom)):
            elixir_dict, triplet_list = boost_all(synergies, carte, deck, collection, setting, elixir_dict, triplet_list)
        pool.remove(carte)
    #collection.reset_final_ratio()
    return deck

def triple_draft_mode(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    triplet_list = set()
    while not deck.plein():
        card1 = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        pool.remove(card1)
        card2 = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        pool.remove(card2)
        card3 = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        pool.remove(card3)
        d = {"1" : card1, "2" : card2, "3" : card3}
        if deck.can_be_added(card1) and deck.can_be_added(card2) and deck.can_be_added(card3):
            choice = ""
            while choice not in d.keys():
                print(f"\nChoose which card do you want to take:\n1 - {card1.nom}: lvl{card1.level}\n2 - {card2.nom}: lvl{card2.level}\n3 - {card3.nom}: lvl{card3.level}\n")
                choice = input("Enter the number associated with the card: ")
            carte = d[choice]
            deck.ajoute_carte(carte)
            print(f"You took {carte.nom} ! That's an excellent choice !\n")
            if not deck.plein():
                deck.affiche()
            elixir_dict, triplet_list = boost_all(synergies, carte, deck, collection, setting, elixir_dict, triplet_list)
        for card in d.keys():
            if deck.can_be_added(d[card]) and d[card] not in deck.deck:
                pool.append(d[card])
    print("Here is your deck:")
    #collection.reset_final_ratio()
    return deck

def triple_draft_mode_app(collection, setting, synergies):

    deck = Deck(setting)
    pool = collection.collection[:]

    boost_under_estm_cards(collection)

    elixir_dict = {}
    triplet_list = set()

    while not deck.plein():

        if not pool:
            return None

        # Tirage de trois cartes sans remise
        drawn_cards = []

        for _ in range(min(3, len(pool))):

            card = random.choices(
                pool,
                weights=[c.final_ratio for c in pool],
                k=1
            )[0]

            pool.remove(card)
            drawn_cards.append(card)

        # On conserve uniquement les cartes admissibles
        choices = [
            card for card in drawn_cards
            if deck.can_be_added(card)
        ]

        if not choices:
            continue

        # Création des propositions
        labels = [
            f"{i + 1} - {card.nom} (lvl {card.level})"
            for i, card in enumerate(choices)
        ]

        choice, confirmed = QInputDialog.getItem(
            None,
            "Triple Draft",
            "Choose a card:",
            labels,
            0,
            False
        )

        # Annulation du Triple Draft
        if not confirmed:
            return None

        # Récupération de la carte sélectionnée
        selected_index = labels.index(choice)
        carte = choices[selected_index]

        deck.ajoute_carte(carte)

        # Mise à jour des ratios et des synergies
        elixir_dict, triplet_list = boost_all(
            synergies,
            carte,
            deck,
            collection,
            setting,
            elixir_dict,
            triplet_list
        )

        # Remise dans le pool des cartes non sélectionnées
        for card in choices:

            if card != carte and deck.can_be_added(card):
                pool.append(card)

    return deck

def suggest_deck(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    triplet_list = set()
    end = False
    while not end and len(deck.deck) < 8:
        for carte in collection.collection:
            if carte not in setting.banlist + deck.deck:
                print(f"{CARDS_STATIC.data[carte.nom]["name"][setting.lang]}")
        print(f"Choose a card or validate your selection by writing \"validate\"\n")
        answer = input("")
        if answer == "validate":
            end = True
            continue
        for carte in collection.collection:
            if carte not in setting.banlist + deck.deck:
                if carte.nom == answer or CARDS_STATIC.data[carte.nom]["name"][setting.lang] == answer:
                    deck.ajoute_carte(carte)
                    if not deck.plein():
                        deck.affiche()
                        time.sleep(3)
                    elixir_dict, triplet_list = boost_all(synergies, carte, deck, collection, setting, elixir_dict, triplet_list)
                    pool.remove(carte)
                    break
        print("Card not found")
    while not deck.plein():
        carte = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        deck.ajoute_carte(carte)
        if (deck.is_card_in_deck(carte.nom)):
            elixir_dict, triplet_list = boost_all(synergies, carte, deck, collection, setting, elixir_dict, triplet_list)
        pool.remove(carte)
    return deck

def suggest_deck_app(collection, setting, synergies):

    from PySide6.QtWidgets import QInputDialog

    deck = Deck(setting)
    pool = collection.collection[:]

    boost_under_estm_cards(collection)

    elixir_dict = {}
    triplet_list = set()
    end = False

    while not end and not deck.plein():

        choices = [
            carte for carte in collection.collection
            if carte not in setting.banlist + deck.deck
        ]

        if not choices:
            break

        labels = [
            CARDS_STATIC.data[carte.nom]["name"][setting.lang]
            for carte in choices
        ]

        labels.append("Validate selection")

        choice, confirmed = QInputDialog.getItem(
            None,
            "Deck Suggester",
            "Choose a card:",
            labels,
            0,
            False
        )

        if not confirmed:
            return None

        if choice == "Validate selection":
            end = True
            continue

        carte = choices[labels.index(choice)]

        deck.ajoute_carte(carte)

        elixir_dict, triplet_list = boost_all(
            synergies,
            carte,
            deck,
            collection,
            setting,
            elixir_dict,
            triplet_list
        )

        if carte in pool:
            pool.remove(carte)

    while not deck.plein():

        if not pool:
            return None

        carte = random.choices(
            pool,
            weights=[c.final_ratio for c in pool],
            k=1
        )[0]

        deck.ajoute_carte(carte)

        elixir_dict, triplet_list = boost_all(
            synergies,
            carte,
            deck,
            collection,
            setting,
            elixir_dict,
            triplet_list
        )

        pool.remove(carte)

    return deck

def auto_evo_hero(deck):
    if not CARDS_STATIC.data[deck.deck[0].nom]["evolution"]:
        for i in range(1, len(deck.deck), 1):
            if CARDS_STATIC.data[deck.deck[i].nom]["evolution"]:
                deck.swap(0, i)
                if CARDS_STATIC.data[deck.deck[i].nom]["champion"]:
                    deck.wild_slot = False
                break
    for i in range(len(deck.deck)):
        if CARDS_STATIC.data[deck.deck[i].nom]["champion"] and i not in (1, 2):
            if not CARDS_STATIC.data[deck.deck[1].nom]["champion"]:
                deck.swap(1, i)
            elif not CARDS_STATIC.data[deck.deck[2].nom]["champion"]:
                deck.swap(2, i)
    if not CARDS_STATIC.data[deck.deck[1].nom]["heros"] and not CARDS_STATIC.data[deck.deck[1].nom]["champion"]:
        for i in range(2, len(deck.deck)):
            if CARDS_STATIC.data[deck.deck[i].nom]["heros"] or CARDS_STATIC.data[deck.deck[i].nom]["champion"]:
                deck.swap(1, i)
                break
    if not CARDS_STATIC.data[deck.deck[2].nom]["heros"] and not CARDS_STATIC.data[deck.deck[2].nom]["evolution"] and not CARDS_STATIC.data[deck.deck[2].nom]["champion"]:
            for i in range(3, len(deck.deck), 1):
                if CARDS_STATIC.data[deck.deck[i].nom]["heros"] or CARDS_STATIC.data[deck.deck[i].nom]["evolution"] or CARDS_STATIC.data[deck.deck[i].nom]["champion"]:
                    deck.swap(2, i)
                    if CARDS_STATIC.data[deck.deck[i].nom]["champion"] and CARDS_STATIC.data[deck.deck[i].nom]["evolution"]:
                        deck.evo_slot = False
                    break