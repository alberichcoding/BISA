# record_data.py - records hand point numbers to a CSV file
import csv
import time
import cv2
from bisa_core import read_image, make_detector, find_hands, to_numbers, draw_points

FILE_NAME = "my_bisindo.csv"
ROWS_PER_KEY = 30  # rows per key press
COUNTDOWN = 3  # seconds to get ready before recording

detector = make_detector()
camera = cv2.VideoCapture(0)
file = open(FILE_NAME, "a", newline="")
writer = csv.writer(file)
letter, left, total, start_time = "", 0, 0, 0

while True:
    image = read_image(camera)
    if image is None:
        break
    hands = find_hands(detector, image)
    if hands and left > 0 and time.time() >= start_time:
        writer.writerow([letter] + to_numbers(hands))
        left -= 1
        total += 1
    wait = start_time - time.time()
    if left > 0 and wait > 0:  # countdown 3, 2, 1
        cv2.putText(image, str(int(wait) + 1), (280, 280),
                    cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 255, 255), 10)
    draw_points(image, hands)
    cv2.putText(image, f"Letter {letter}  left {left}  total {total}", (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
    cv2.imshow("BISA Recorder (a-z = record, Esc = done)", image)
    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # Esc
        break
    if ord("a") <= key <= ord("z") and left == 0:
        letter, left = chr(key).upper(), ROWS_PER_KEY
        start_time = time.time() + COUNTDOWN

file.close()
camera.release()
cv2.destroyAllWindows()
print("New rows saved:", total)
