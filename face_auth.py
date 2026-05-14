import cv2
import os

# folder to store faces
FACE_FOLDER = "static/faces"

if not os.path.exists(FACE_FOLDER):
    os.makedirs(FACE_FOLDER)


# ===============================
# Capture Face During Registration
# ===============================
def capture_face(vehicle):

    cam = cv2.VideoCapture(0)

    while True:

        ret, frame = cam.read()

        cv2.imshow("Capture Face - Press SPACE", frame)

        key = cv2.waitKey(1)

        if key == 32:   # space key

            path = os.path.join(FACE_FOLDER, vehicle + ".jpg")

            cv2.imwrite(path, frame)

            break

    cam.release()
    cv2.destroyAllWindows()

    return path


# ===============================
# Verify Face During Delivery
# ===============================
def verify_face(vehicle):

    cam = cv2.VideoCapture(0)

    stored_image = os.path.join(FACE_FOLDER, vehicle + ".jpg")

    if not os.path.exists(stored_image):

        return False

    stored = cv2.imread(stored_image,0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    while True:

        ret, frame = cam.read()

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray,1.3,5)

        for (x,y,w,h) in faces:

            cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)

            captured = gray[y:y+h,x:x+w]

            if captured.shape == stored.shape:

                diff = cv2.absdiff(captured,stored)

                score = diff.mean()

                if score < 50:

                    cam.release()
                    cv2.destroyAllWindows()

                    return True

        cv2.imshow("Face Verification",frame)

        if cv2.waitKey(1) == 27:
            break

    cam.release()
    cv2.destroyAllWindows()

    return False