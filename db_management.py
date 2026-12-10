import csv
from synergy import *
from cartes import *
import pandas as pd

def save_bdd(collection, filename="static/base_de_donnee.csv"):
    with open(filename, "w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["nom", "ratio", "level"])
        for carte in sorted(collection.collection, key=lambda x:x.nom):
            writer.writerow([carte.nom, carte.ratio, carte.level])

def load_bdd(filename = "static/base_de_donnee.csv"):
    df = pd.read_csv(filename)
    return df.values.tolist()

def save_synergy(synergies, filename="global/synergies.csv"):
    with open(filename, "w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["card1", "card2", "win", "lose"])
        for synergy in synergies.synergies:
            writer.writerow([synergy.first.nom, synergy.second.nom, synergy.win, synergy.lose])

def load_synergy(synergies, collection, filename = "global/synergies.csv"):
    df = pd.read_csv(filename)
    for _, row in df.iterrows():
        synergies.add_synergy(collection.get_card(row["card1"]), collection.get_card(row["card2"]), int(row["win"]), int(row["lose"]))

def sync_preset(main, bdd):
    existing_cards = main.collection.get_cards()
    if len(existing_cards) == len(CARDS_STATIC.data.keys()):
        return bdd
    for card in CARDS_STATIC.data.keys():
        if card not in existing_cards:
            bdd.append([card, 1, 16])
            print(f"New card added : {CARDS_STATIC.data[card]["name"][main.setting.lang]}")
    return sorted(bdd)