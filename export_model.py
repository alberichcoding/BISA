# export_model.py - prepares one model file per sign language for BISA Web
import json
import random
from bisa_core import LANGUAGES, read_csv, add_copies

MAX_PER_LETTER = 800  # keeps the web page fast

for language in LANGUAGES:
    X, y = read_csv(f"train_{language}.csv")
    pairs = list(zip(*add_copies(X, y)))
    random.seed(42)
    random.shuffle(pairs)

    counts, data, label = {}, [], []
    for numbers, letter in pairs:
        if counts.get(letter, 0) < MAX_PER_LETTER:
            counts[letter] = counts.get(letter, 0) + 1
            data.append([round(a, 3) for a in numbers])
            label.append(letter)

    with open(f"web/model_{language}.json", "w") as f:
        json.dump({"k": 5, "data": data, "label": label}, f, separators=(",", ":"))
    print(language, "saved:", len(label), "examples for", len(counts), "letters")
