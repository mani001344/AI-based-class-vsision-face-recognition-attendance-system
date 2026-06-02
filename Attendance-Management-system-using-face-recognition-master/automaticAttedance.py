import tkinter as tk
from tkinter import *
import os, cv2
import csv
import pandas as pd
import datetime
import time

haarcasecade_path = "haarcascade_frontalface_default.xml"
trainimagelabel_path = "TrainingImageLabel/Trainner.yml"
trainimage_path = "TrainingImage"
studentdetail_path = "StudentDetails/studentdetails.csv"
attendance_path = "Attendance"


def subjectChoose(text_to_speech):

    def FillAttendance():
        sub = tx.get().strip()

        if sub == "":
            text_to_speech("Please enter the subject name")
            return

        # Check required files
        if not os.path.exists(trainimagelabel_path):
            text_to_speech("Model not found, please train model")
            return

        if not os.path.exists(studentdetail_path):
            text_to_speech("Student details file missing")
            return

        if not os.path.exists(haarcasecade_path):
            text_to_speech("Haarcascade file missing")
            return

        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            recognizer.read(trainimagelabel_path)

            faceCascade = cv2.CascadeClassifier(haarcasecade_path)

            # ✅ FIX: Read Enrollment as STRING to match LBPH int → str comparison
            df = pd.read_csv(studentdetail_path, dtype={"Enrollment": str})

            if "Enrollment" not in df.columns or "Name" not in df.columns:
                text_to_speech("Invalid student details file")
                return

            cam = cv2.VideoCapture(0)
            if not cam.isOpened():
                text_to_speech("Camera not working")
                return

            # ✅ FIX: Added Time, Date, Subject columns
            attendance = pd.DataFrame(columns=["Enrollment", "Name", "Time", "Date", "Subject"])

            start_time = time.time()
            duration = 5  # seconds

            while True:
                ret, im = cam.read()
                if not ret:
                    break

                gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
                faces = faceCascade.detectMultiScale(gray, 1.2, 5)

                for (x, y, w, h) in faces:
                    Id, conf = recognizer.predict(gray[y:y+h, x:x+w])

                    if conf < 70:
                        # ✅ FIX: Convert Id to string for correct CSV lookup (type mismatch fix)
                        # This was the ROOT CAUSE of "previous student's name" bug:
                        # LBPH returns int but CSV stores Enrollment as string → lookup always failed
                        name_row = df.loc[df["Enrollment"] == str(Id), "Name"]

                        if not name_row.empty:
                            name = name_row.iloc[0]
                        else:
                            name = "Unknown"

                        # Capture current time and date for each recognition
                        now = datetime.datetime.now()
                        cur_date = now.strftime("%Y-%m-%d")
                        cur_time = now.strftime("%H:%M:%S")

                        # Only add if not already in attendance (avoid duplicates during loop)
                        if str(Id) not in attendance["Enrollment"].astype(str).values:
                            new_row = pd.DataFrame([{
                                "Enrollment": str(Id),
                                "Name": name,
                                "Time": cur_time,
                                "Date": cur_date,
                                "Subject": sub
                            }])
                            attendance = pd.concat([attendance, new_row], ignore_index=True)

                        cv2.rectangle(im, (x, y), (x+w, y+h), (0, 255, 0), 3)
                        cv2.putText(im, f"{Id}-{name}", (x, y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
                    else:
                        cv2.rectangle(im, (x, y), (x+w, y+h), (0, 0, 255), 3)
                        cv2.putText(im, "Unknown", (x, y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

                cv2.imshow("Filling Attendance", im)

                if time.time() - start_time > duration:
                    break

                if cv2.waitKey(1) & 0xFF == 27:
                    break

            cam.release()
            cv2.destroyAllWindows()

            if attendance.empty:
                text_to_speech("No face recognized")
                return

            # ✅ Save attendance per subject in its own folder
            now = datetime.datetime.now()
            date = now.strftime("%Y-%m-%d")
            timeStamp = now.strftime("%H-%M-%S")

            # ✅ FIX: Add numeric column named after date (value=1 = present).
            # show_attendance.py uses this column to calculate attendance percentage.
            # Without this column, mean() had no numeric data → always showed 0%.
            attendance[date] = 1

            folder = os.path.join(attendance_path, sub)
            os.makedirs(folder, exist_ok=True)

            filename = os.path.join(folder, f"{sub}_{date}_{timeStamp}.csv")
            attendance.to_csv(filename, index=False)

            text_to_speech(f"Attendance saved for {sub}")

            # ✅ Calculate and show attendance percentage
            _show_attendance_with_percentage(subject, filename, sub, df)

        except Exception as e:
            print("Error:", e)
            text_to_speech("Error occurred")
            cv2.destroyAllWindows()

    def _show_attendance_with_percentage(parent, filename, sub, all_students_df):
        """Show attendance table with percentage for all registered students."""
        from glob import glob

        folder = os.path.join(attendance_path, sub)
        all_files = glob(os.path.join(folder, f"{sub}_*.csv"))

        # Load all session files and merge
        df_list = []
        for f in all_files:
            try:
                df_list.append(pd.read_csv(f, dtype={"Enrollment": str}))
            except Exception:
                continue

        if not df_list:
            return

        # Combine all sessions — count present days per student
        combined = pd.concat(df_list, ignore_index=True)
        present_counts = combined.groupby(["Enrollment", "Name"]).size().reset_index(name="Days_Present")
        total_sessions = len(all_files)

        # Calculate percentage
        present_counts["Total_Sessions"] = total_sessions
        present_counts["Attendance_%"] = (
            (present_counts["Days_Present"] / total_sessions * 100).round(1).astype(str) + "%"
        )

        # Show in new window
        root = tk.Toplevel(parent)
        root.title(f"Attendance - {sub}")
        root.configure(bg="#1f2937")

        headers = ["Enrollment", "Name", "Days Present", "Total Sessions", "Attendance %"]
        for c, h in enumerate(headers):
            tk.Label(root, text=h, borderwidth=1, relief="solid", width=16,
                     bg="#111827", fg="#00ffcc", font=("Arial", 11, "bold")).grid(row=0, column=c, padx=1, pady=1)

        for r, row in present_counts.iterrows():
            vals = [row["Enrollment"], row["Name"], row["Days_Present"],
                    row["Total_Sessions"], row["Attendance_%"]]
            for c, val in enumerate(vals):
                pct = float(str(row["Attendance_%"]).replace("%", ""))
                bg = "#1a3a2a" if pct >= 75 else "#3a1a1a"
                tk.Label(root, text=val, borderwidth=1, relief="solid", width=16,
                         bg=bg, fg="white", font=("Arial", 11)).grid(row=r+1, column=c, padx=1, pady=1)

    # ====================== GUI ======================

    subject = tk.Toplevel()
    subject.title("Subject")
    subject.geometry("500x300")
    subject.configure(bg="#121f31")

    tk.Label(subject, text="Enter Subject Name",
             font=("Arial", 16), bg="#121f31", fg="white").pack(pady=20)

    tx = tk.Entry(subject, font=("Arial", 16))
    tx.pack()

    tk.Button(subject, text="Fill Attendance",
              command=FillAttendance, bg="#22c55e", fg="white",
              font=("Arial", 13, "bold")).pack(pady=20)

    def open_folder():
        s = tx.get().strip()
        folder = os.path.join(attendance_path, s)
        if os.path.exists(folder):
            try:
                os.startfile(folder)
            except Exception:
                import subprocess
                subprocess.call(["xdg-open", folder])
        else:
            text_to_speech("Folder not found")

    tk.Button(subject, text="Check Sheets",
              command=open_folder, bg="#3b82f6", fg="white",
              font=("Arial", 13)).pack()
