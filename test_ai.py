# test_ai.py - Experiment 1: tests the AI with people and phones it has never seen
import csv
import glob
from collections import Counter, defaultdict
import joblib
from bisa_core import LANGUAGES, read_csv

with open("results_exp1.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["language", "condition", "letter", "trials", "correct"])
    for language in LANGUAGES:
        model = joblib.load(f"model_{language}.joblib")
        wrong = Counter()
        for name in sorted(glob.glob(f"test_{language}_*.csv")):
            X, y = read_csv(name)
            condition = name.replace(f"test_{language}_", "").replace(".csv", "")
            counts = defaultdict(lambda: [0, 0])  # [trials, correct]
            for correct, guess in zip(y, model.predict(X)):
                counts[correct][0] += 1
                counts[correct][1] += int(correct == guess)
                if correct != guess:
                    wrong[f"{correct} guessed as {guess}"] += 1
            for letter, (trials, right) in sorted(counts.items()):
                writer.writerow([language, condition, letter, trials, right])
            total = sum(right for trials, right in counts.values())
            print(f"{language} {condition}: {total}/{len(y)} correct = {total / len(y) * 100:.1f}%")
        print("Most common mistakes:", wrong.most_common(5))
