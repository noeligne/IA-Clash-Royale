from cartes import *
from db_management import *
from config import Config
from itertools import combinations
import math

class SynergiesJson:
    def __init__(self):
        self.data = Config("./global/synergies.json")
        self.pairs = self.data.data.get("Pairs", {})
        self.triplets = self.data.data.get("Triplets", {})
        self.quadruplets = self.data.data.get("Quadruplets", {})
        self.type_mapping = {2: self.pairs, 3: self.triplets, 4: self.quadruplets}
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
        for i in range(2, self.type_number + 2):
            for card_list in combinations(deck.deck, i):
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