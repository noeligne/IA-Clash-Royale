from cartes import *
from db_management import *
from config import Config
from itertools import combinations
import math

class Synergies:
    def __init__(self):
        self.synergies = []
        self.by_card = {}
        self.data = Config("./global/synergies.json")

    def rebuild_index(self):
        self.by_card = {}

        for syn in self.synergies:
            self.by_card.setdefault(syn.first.nom, []).append(syn)
            self.by_card.setdefault(syn.second.nom, []).append(syn)
    
    def add_synergy(self, first, second, win, lose):
        for syn in self.synergies:
            if (syn.is_card_in(first) and syn.is_card_in(second)):
                return
        self.synergies.append(Pair(first, second, win, lose))
    
    def update_synergy(self, first, second, score):
        for syn in self.synergies:
            if (syn.is_card_in(first) and syn.is_card_in(second)):
                if (score < 0):
                    syn.lose += 1
                elif (score > 0):
                    syn.win += 1
                return
        if (score < 0):
            self.add_synergy(first, second, 0, 1)
        elif (score > 0):
            self.add_synergy(first, second, 1, 0)
        else:
            self.add_synergy(first, second, 0, 0)
    
    def pull_boost(self, card):
        for syn in self.by_card.get(card.nom, []):
            if (syn.first.nom == card.nom):
                syn.second.final_ratio = syn.second.final_ratio * (1 + syn.get_bonus())
            else:
                syn.first.final_ratio = syn.first.final_ratio * (1 + syn.get_bonus())

    def build_pair_dict(self):
        d = {}
        for pair in self.synergies:
            key = "|".join(sorted(card.nom for card in pair.couple))
            d[key] = {"wins" : pair.win, "losses" : pair.lose, "total" : pair.win + pair.lose}
        return d

    def save_synergies(self):
        self.data.data = {"Pairs" : self.build_pair_dict(),
                     "Triplets" : TRIPLETS.data.data}
        self.data.save()

class Pair:
    def __init__(self, first_card, second_card, win, lose):
        self.first = first_card
        self.second = second_card
        self.couple = (self.first, self.second)
        self.win = win
        self.lose = lose

    def get_bonus(self):
        if (self.win == 0 and self.lose == 0):
            return 0
        total = self.win + self.lose
        defeat_factor = max(0.5, min(1.1, (total) / 20))
        bonus = (self.win - (self.lose * defeat_factor)) / (total) * math.log(total + 1)
        return max(-0.9, min(1.5, bonus))
    
    def is_card_in(self, card):
        return card in self.couple

class SynergiesJson:
    def __init__(self):
        self.data = Config("./global/synergies.json")
        self.pairs = self.data.data.get("Pairs", {})
        self.triplets = self.data.data.get("Triplets", {})
        self.type_mapping = {2: self.pairs, 3: self.triplets}
        self.type_number = len(self.type_mapping.keys())

    def get_key(self, card_list):
        return "|".join(sorted(card.nom for card in card_list))

    def update(self, card_list, score):
        if score == 0:
            return
        synergy_type = self.type_mapping.get(len(card_list))
        if synergy_type is None:
            return
        key = self.get_key(card_list)
        if key not in synergy_type.keys():
            synergy_type[key] = {"wins" : 0, "losses" : 0, "total" : 0}
        if score > 0:  
            synergy_type[key]["wins"] += 1
        elif score < 0:
            synergy_type[key]["losses"] += 1
        synergy_type[key]["total"] += 1

    def update_synergies(self, deck, score):
        if score == 0:
            return
        for card_list in combinations(deck.deck, 2):
            self.update(card_list, score)
        for card_list in combinations(deck.deck, 3):
            self.update(card_list, score)
        self.data.save()

    def get_bonus_by_key(self, key):
        length = len(key.split("|"))
        synergy_type = self.type_mapping.get(length)
        if synergy_type is None:
            return 0
        entry = synergy_type.get(key)
        if entry is None:
            return 0
        total = entry["total"]
        win = entry["wins"]
        loss = entry["losses"]
        if total == 0:
            return 0
        defeat_factor = max(0.5 + (length - 2) * 0.05, min(1.1 - (length - 2) * 0.05, (total) / 20))
        bonus = (win - (loss * defeat_factor)) / (total) * math.log(total + 1)
        final_bonus = bonus * (0.2 ** (length - 2))
        return max(-0.9 / (2 ** (length - 2)), min(1.5 * (0.167 ** (length - 2)), final_bonus))

    def boost_synergies(self, deck, collection, boosted = None):
        length = len(deck.deck)
        if boosted is None:
            boosted = set()
        if length < 1:
            return boosted
        available = [card for card in collection.collection if card not in deck.deck]
        for i in range(1, self.type_number + 1):
            if i == 1:
                for card in available:
                    key = self.get_key((card, deck.deck[-1]))
                    if key in boosted:
                        continue
                    card.final_ratio *= 1 + self.get_bonus_by_key(key)
                    boosted.add(key)
                continue
            for c in combinations(deck.deck, i):
                for card in available:
                    key = self.get_key((*c, card))
                    if key in boosted:
                        continue
                    card.final_ratio *= 1 + self.get_bonus_by_key(key)
                    boosted.add(key)
        return boosted

    def build_pair_dict(self):
        d = {}
        for pair in self.synergies:
            key = "|".join(sorted(card.nom for card in pair.couple))
            d[key] = {"wins" : pair.win, "losses" : pair.lose, "total" : pair.win + pair.lose}
        return d

    def save_synergies(self, synergies):
        self.data.data = {"Pairs" : synergies.build_pair_dict(),
                        "Triplets" : TRIPLETS.data.data}
        self.data.save()

class Triplet:
    def __init__(self):
        self.data = Config("./global/triplet.json")

    def get_key(self, card_list):
        return "|".join(sorted(card.nom for card in card_list))

    def update_triplet(self, card_list, score):
        if score == 0:
            return
        key = self.get_key(card_list)
        if key not in self.data.data.keys():
            self.data.data[key] = {"wins" : 0, "losses" : 0, "total" : 0}
        if score > 0:
            self.data.data[key]["wins"] += 1
        elif score < 0:
            self.data.data[key]["losses"] += 1
        self.data.data[key]["total"] += 1

    def deck_score(self, deck, score):
        for card_list in combinations(deck.deck, 3):
            self.update_triplet(card_list, score)
        self.data.save()

    def get_bonus_by_key(self, key):
        entry = self.data.data.get(key)
        if entry is None:
            return 0
        total = entry["total"]
        win = entry["wins"]
        loss = entry["losses"]
        defeat_factor = max(0.6, min(0.95, (total) / 20))
        bonus = (win - (loss * defeat_factor)) / (total) * math.log(total + 1)
        final_bonus = bonus * 0.15
        return max(-0.45, min(0.25, final_bonus))

    def boost_triplets(self, deck, collection, boosted = None):
        length = len(deck.deck)
        if boosted is None:
            boosted = set()
        if length < 2:
            return boosted
        available = [card for card in collection.collection if card not in deck.deck]
        for c in combinations(deck.deck, 2):
            for card in available:
                key = self.get_key((*c, card))
                if key in boosted:
                    continue
                card.final_ratio *= 1 + self.get_bonus_by_key(key)
                boosted.add(key)
        return boosted

TRIPLETS = Triplet()