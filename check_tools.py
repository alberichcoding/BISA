# check_tools.py - checks that all BISA tools are installed
import sys
import cv2
import mediapipe as mp
import sklearn

print("Python   :", sys.version.split()[0])
print("OpenCV   :", cv2.__version__)
print("MediaPipe:", mp.__version__)
print("sklearn  :", sklearn.__version__)
print("All tools ready. Let's start BISA!")
