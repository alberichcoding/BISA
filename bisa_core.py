# bisa_core.py - shared BISA tools: image -> hand points -> 84 numbers
import csv
import math
from collections import namedtuple
import cv2
import mediapipe as mp

LANGUAGES = ["bisindo", "sibi"]
Point = namedtuple("Point", "x y")


def read_image(camera):  # mirrored 640 x 480 image
    ok, image = camera.read()
    if not ok:
        return None
    height, width, _ = image.shape
    w = min(width, height * 4 // 3)  # middle part, shape 4:3
    h = min(height, width * 3 // 4)
    left, top = (width - w) // 2, (height - h) // 2
    image = cv2.resize(image[top:top + h, left:left + w], (640, 480))
    return cv2.flip(image, 1)


def make_detector():
    options = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path="hand_landmarker.task"),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        num_hands=2,
        min_hand_detection_confidence=0.3,
        min_hand_presence_confidence=0.3)
    return mp.tasks.vision.HandLandmarker.create_from_options(options)


def find_hands(detector, image):
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    photo = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = detector.detect(photo)
    return sorted(result.hand_landmarks, key=lambda hand: hand[0].x)


def draw_points(image, hands):
    height, width, _ = image.shape
    for hand in hands:
        for point in hand:
            center = (int(point.x * width), int(point.y * height))
            cv2.circle(image, center, 4, (0, 255, 0), -1)


def to_numbers(hands):
    ref = hands[0][0]  # wrist of the first hand
    point9 = hands[0][9]  # base of the middle finger
    scale = max(math.dist((ref.x, ref.y), (point9.x, point9.y)), 1e-6)
    numbers = []
    for i in range(2):
        if i < len(hands):
            for point in hands[i]:
                numbers.append((point.x - ref.x) / scale)
                numbers.append((point.y - ref.y) / scale)
        else:
            numbers.extend([0.0] * 42)  # second hand is missing
    return numbers


def read_csv(file_name):
    X, y = [], []
    with open(file_name) as f:
        for row in csv.reader(f):
            y.append(row[0])
            X.append([float(a) for a in row[1:]])
    return X, y


# --- Extra examples: the same sign, tilted a little and mirrored ---
def tilt(numbers, degrees, side):  # side: 1 = normal, -1 = mirrored
    cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    hands = []
    for start in (0, 42):
        if any(numbers[start:start + 42]):  # skip a missing hand
            hand = []
            for i in range(start, start + 42, 2):
                x = numbers[i] * side * 4 / 3  # 4/3 = shape of the camera image
                y = numbers[i + 1]
                hand.append(Point((x * cos - y * sin) * 3 / 4, x * sin + y * cos))
            hands.append(hand)
    hands.sort(key=lambda hand: hand[0].x)
    return to_numbers(hands)


def add_copies(X, y):  # 1 example becomes 6 examples
    new_X, new_y = [], []
    for numbers, letter in zip(X, y):
        for degrees in (0, -15, 15):
            for side in (1, -1):
                new_X.append(tilt(numbers, degrees, side))
                new_y.append(letter)
    return new_X, new_y
