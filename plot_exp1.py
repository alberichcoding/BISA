# plot_exp1.py - Experiment 1: draws two bar charts for each sign language
import csv
import matplotlib.pyplot as plt
from bisa_core import LANGUAGES


def draw_chart(scores, title, file_name):
    names = sorted(scores, key=lambda name: scores[name][1] / scores[name][0], reverse=True)
    plt.figure(figsize=(8, 4.5))
    plt.bar(names, [scores[name][1] / scores[name][0] * 100 for name in names])
    plt.ylim(0, 100)
    plt.ylabel("Accuracy (%)")
    plt.title(title)
    plt.savefig(file_name, dpi=200)
    print("Chart saved:", file_name)


for language in LANGUAGES:
    conditions, letters = {}, {}  # name -> [trials, correct]
    with open("results_exp1.csv") as f:
        for row in csv.DictReader(f):
            if row["language"] == language:
                for table, name in ((conditions, row["condition"]), (letters, row["letter"])):
                    table.setdefault(name, [0, 0])
                    table[name][0] += int(row["trials"])
                    table[name][1] += int(row["correct"])
    big = language.upper()
    draw_chart(conditions, f"{big} accuracy in different conditions", f"chart_{language}_conditions.png")
    draw_chart(letters, f"{big} accuracy per letter", f"chart_{language}_letters.png")
