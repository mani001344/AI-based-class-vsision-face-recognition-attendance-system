import csv
import os
import cv2


def TakeImage(l1, l2, haarcasecade_path, trainimage_path, message, err_screen, text_to_speech):
    # FIX 1: check each field independently with proper elif chain (was using 'and' which missed combined case display)
    if l1 == "" and l2 == "":
        t = "Please enter your Enrollment Number and Name."
        text_to_speech(t)
        err_screen()
        return  # FIX 2: early return to prevent further execution
    elif l1 == "":
        t = "Please enter your Enrollment Number."
        text_to_speech(t)
        err_screen()
        return
    elif l2 == "":
        t = "Please enter your Name."
        text_to_speech(t)
        err_screen()
        return

    try:
        cam = cv2.VideoCapture(0)

        # FIX 3: guard against camera not opening
        if not cam.isOpened():
            t = "Camera not found or could not be opened."
            text_to_speech(t)
            message.configure(text=t)
            return

        detector = cv2.CascadeClassifier(haarcasecade_path)

        # FIX 4: guard against missing or invalid haarcascade file
        if detector.empty():
            t = "Haarcascade file not found or invalid."
            text_to_speech(t)
            message.configure(text=t)
            cam.release()
            return

        Enrollment = str(l1).strip()   # FIX 5: ensure string and strip whitespace
        Name = str(l2).strip()
        sampleNum = 0
        directory = Enrollment + "_" + Name
        path = os.path.join(trainimage_path, directory)
        os.makedirs(path, exist_ok=False)  # FIX 6: makedirs handles nested dirs; exist_ok=False keeps FileExistsError

        while True:
            ret, img = cam.read()

            # FIX 7: guard against failed frame read
            if not ret or img is None:
                break

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)
                sampleNum += 1

                # FIX 8: removed backslash + space `"\\ "` in path — caused invalid filename
                img_path = os.path.join(
                    path,
                    f"{Name}_{Enrollment}_{sampleNum}.jpg"
                )
                cv2.imwrite(img_path, gray[y: y + h, x: x + w])
                cv2.imshow("Frame", img)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            elif sampleNum > 50:
                break

        cam.release()
        cv2.destroyAllWindows()

        # FIX 9: ensure StudentDetails directory exists before writing
        os.makedirs("StudentDetails", exist_ok=True)

        csv_path = "StudentDetails/studentdetails.csv"   # FIX 10: forward slash for cross-platform
        row = [Enrollment, Name]

        # FIX 11: removed explicit csvFile.close() — `with` block handles it automatically
        # FIX 12: use newline="" to prevent blank rows on Windows
        with open(csv_path, "a+", newline="") as csvFile:
            writer = csv.writer(csvFile, delimiter=",")
            writer.writerow(row)

        res = f"Images Saved for ER No: {Enrollment}  Name: {Name}"
        message.configure(text=res)
        text_to_speech(res)

    except FileExistsError:
        # FIX 13: was overwriting the exception variable `F` with a string (bad practice)
        t = "Student data already exists."
        message.configure(text=t)   # FIX 14: also update the UI message label
        text_to_speech(t)

    except Exception as e:
        # FIX 15: bare except replaced — catch unexpected errors and report them
        t = f"An unexpected error occurred: {str(e)}"
        message.configure(text=t)
        text_to_speech("An unexpected error occurred.")
        cv2.destroyAllWindows()