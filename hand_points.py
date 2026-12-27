# hand_points.py - shows 21 points for each hand
import cv2
from bisa_core import read_image, make_detector, find_hands, draw_points

detector = make_detector()
camera = cv2.VideoCapture(0)

while True:
    image = read_image(camera)
    if image is None:
        break
    hands = find_hands(detector, image)
    draw_points(image, hands)
    cv2.putText(image, f"Hands: {len(hands)}", (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    cv2.imshow("BISA Hand Points (q = quit, p = print)", image)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("p") and hands:
        wrist = hands[0][0]
        index_tip = hands[0][8]
        print(f"wrist x={wrist.x:.3f} y={wrist.y:.3f}")
        print(f"index fingertip x={index_tip.x:.3f} y={index_tip.y:.3f}")
    if key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
