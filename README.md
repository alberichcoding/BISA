# BISA: BISINDO and SIBI Alphabet Tutor

BISA helps children learn the alphabet in two Indonesian sign languages, BISINDO and SIBI. The camera finds 21 points on each hand, turns them into 84 numbers, and the AI guesses the letter. The web app shows a letter, checks your sign, and counts your score.

BISA never saves or sends camera images.

## Run the web app

```
cd web
python -m http.server 8000
```

On a Mac, type `python3` instead of `python`. Open http://localhost:8000 in Chrome and allow the camera. The page needs internet to load MediaPipe.

- **BISINDO / SIBI** changes the sign language. BISINDO has 26 letters. SIBI has 24, because the dataset has no J and Z.
- **Skip this letter** goes to the next letter.
- If it says `Hands found: 0`, show your whole hand and wrist in bright light.

## Set up Python

You need Python 3.13. Open a terminal in this folder.

Windows:

```
py -3.13 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Mac:

```
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Then check the tools with `python check_tools.py`.

## Programs

| File | What it does |
|---|---|
| `check_tools.py` | checks that all tools are installed |
| `camera_test.py` | checks the camera |
| `bisa_core.py` | shared functions: image, hand points, 84 numbers |
| `hand_points.py` | shows 21 points on each hand |
| `record_data.py` | records hand numbers to `my_bisindo.csv` |
| `train_ai.py` | trains KNN and Random Forest for both languages |
| `test_ai.py` | Experiment 1: tests the AI with new people and phones |
| `plot_exp1.py` | draws the charts for Experiment 1 |
| `export_model.py` | prepares the AI for the web app |
| `web/` | the web app |

## Train with new data

Each CSV row is one letter and 84 numbers.

1. Add rows to `train_bisindo.csv` or `train_sibi.csv`.
2. Run `train_ai.py`, `test_ai.py`, `plot_exp1.py`, and `export_model.py`.
3. Reload the web page with Ctrl + Shift + R (Mac: Cmd + Shift + R).

## Results

The test photos come from people or phones that are not in the training data.

| Language | Condition | Correct |
|---|---|---|
| BISINDO | bright | 103/137 = 75.2% |
| BISINDO | dim | 89/128 = 69.5% |
| BISINDO | clothes behind the hand | 129/158 = 81.6% |
| BISINDO | busy background | 97/135 = 71.9% |
| SIBI | plain background | 207/239 = 86.6% |
| SIBI | busy background (added by computer) | 618/756 = 81.7% |

![BISINDO accuracy per letter](chart_bisindo_letters.png)
![SIBI accuracy per letter](chart_sibi_letters.png)

## Limitations

- The hardest letters are P and T in BISINDO, and R in SIBI.
- BISINDO results only count photos where the computer found the right number of hands.
- The signs come from public datasets and have not been checked by a Deaf teacher.