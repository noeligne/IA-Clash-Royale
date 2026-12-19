import random
from cartes import *
from synergy import *
import time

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

def new_boost_all(synergies, deck, collection, setting, elixir_dict, used):
    used = synergies.boost_synergies(deck, collection, used)
    delete_elixir_boost(collection, elixir_dict)
    elixir_dict = boost_elixir(deck, setting, collection)
    apply_elixir_boost(collection, elixir_dict)
    return elixir_dict, used

def tirage_aleatoire(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    used = set()
    while not deck.plein():
        carte = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        deck.ajoute_carte(carte)
        if (deck.is_card_in_deck(carte.nom)):
            elixir_dict, used = new_boost_all(synergies, deck, collection, setting, elixir_dict, used)
        pool.remove(carte)
    #collection.reset_final_ratio()
    return deck

def triple_draft_mode(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    used = set()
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
            elixir_dict, used = new_boost_all(synergies, deck, collection, setting, elixir_dict, used)
        for card in d.keys():
            if deck.can_be_added(d[card]) and d[card] not in deck.deck:
                pool.append(d[card])
    print("Here is your deck:")
    #collection.reset_final_ratio()
    return deck

def suggest_deck(collection, setting, synergies):
    deck = Deck(setting)
    pool = collection.collection[:]
    boost_under_estm_cards(collection)
    elixir_dict = {}
    used = set()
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
                    elixir_dict, used = new_boost_all(synergies, deck, collection, setting, elixir_dict, used)
                    pool.remove(carte)
                    break
        print("Card not found")
    while not deck.plein():
        carte = random.choices(pool, weights = [c.final_ratio for c in pool], k=1)[0]
        deck.ajoute_carte(carte)
        if (deck.is_card_in_deck(carte.nom)):
            elixir_dict, used = new_boost_all(synergies, deck, collection, setting, elixir_dict, used)
        pool.remove(carte)
    return deck

def update_position_auto_evo(list, index, new_index):
    for i, (idx, card) in enumerate(list):
        if idx == index:
            list[i] = (new_index, card)
            break
    return sorted(list, key=lambda x:x[0])

def auto_evo_hero(deck):
    evolutions = []
    heros = []
    champions = []
    for i, card in enumerate(deck.deck):
        if CARDS_STATIC.data[card.nom]["evolution"]:
            evolutions.append((i, card))
        if CARDS_STATIC.data[card.nom]["heros"]:
            heros.append((i, card))
        if CARDS_STATIC.data[card.nom]["champion"]:
            champions.append((i, card))
    if not champions and not evolutions and not heros:
        return
    if evolutions:
        if not CARDS_STATIC.data[deck.deck[0].nom]["evolution"]:
            if (0, deck.deck[0]) in heros:
                heros = update_position_auto_evo(heros, 0, evolutions[0][0])
            elif (0, deck.deck[0]) in champions:
                champions = update_position_auto_evo(champions, 0, evolutions[0][0])
            deck.swap(0, evolutions[0][0])
        if evolutions[0] in champions:
            champions.remove(evolutions[0])
            deck.wild_slot = False
        if evolutions[0] in heros:
            heros.remove(evolutions[0])
        evolutions.pop(0)
    if champions:
        if not CARDS_STATIC.data[deck.deck[1].nom]["champion"]:
            if (1, deck.deck[1]) in heros:
                heros = update_position_auto_evo(heros, 1, champions[0][0])
            if (1, deck.deck[1]) in evolutions:
                evolutions = update_position_auto_evo(evolutions, 1, champions[0][0])
            deck.swap(1, champions[0][0])
        if champions[0] in evolutions:
            evolutions.remove(champions[0])
        champions.pop(0)
        if champions:
            if not CARDS_STATIC.data[deck.deck[2].nom]["champion"]:
                if (2, deck.deck[2]) in heros:
                    heros = update_position_auto_evo(heros, 2, champions[0][0])
                if (2, deck.deck[2]) in evolutions:
                    evolutions = update_position_auto_evo(evolutions, 2, champions[0][0])
                deck.swap(2, champions[0][0])
            if champions[0] in evolutions:
                evolutions.remove(champions[0])
                deck.evo_slot = False
            champions.pop(0)
            return
    if heros:
        if not CARDS_STATIC.data[deck.deck[1].nom]["heros"] and not CARDS_STATIC.data[deck.deck[1].nom]["champion"]:
            if (1, deck.deck[1]) in evolutions:
                evolutions = update_position_auto_evo(evolutions, 1, heros[0][0])
            deck.swap(1, heros[0][0])
        if heros[0] in evolutions:
            evolutions.remove(heros[0])
        heros.pop(0)
    if not deck.wild_slot:
        return 
    if not CARDS_STATIC.data[deck.deck[2].nom]["heros"] and not CARDS_STATIC.data[deck.deck[2].nom]["evolution"] and not CARDS_STATIC.data[deck.deck[2].nom]["champion"]:
        all_types = sorted({index: card for index, card in evolutions + heros + champions}.items(), key=lambda x:x[0])
        if len(all_types) > 0:
            deck.swap(2, all_types[0][0])