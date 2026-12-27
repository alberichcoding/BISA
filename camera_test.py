# camera_test.py - turns on the laptop camera and shows the image
import cv2

camera = cv2.VideoCapture(0)  # 0 = built-in laptop camera

if not camera.isOpened():
    print("The camera could not be opened.")
    print("Check: System Settings > Privacy & Security > Camera")
    raise SystemExit

while True:
    ok, image = camera.read()  # grab one frame
    if not ok:
        break
    image = cv2.flip(image, 1)  # flipped like a mirror
    cv2.putText(image, "BISA", (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
    cv2.imshow("BISA Camera Test (press q to quit)", image)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
