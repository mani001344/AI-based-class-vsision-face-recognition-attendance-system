from glob import glob
import os
import pandas as pd
import tkinter as tk
import csv

def subjectchoose(text_to_speech):

    def calculate_attendance():
        Subject = tx.get().strip()

        if Subject == "":
            text_to_speech("Please enter the subject name.")
            return

        folder_path = os.path.join("Attendance", Subject)

        # ✅ Check folder exists
        if not os.path.exists(folder_path):
            text_to_speech("Subject folder not found")
            return

        filenames = glob(os.path.join(folder_path, f"{Subject}_*.csv"))

        # ✅ FIX: avoid IndexError
        if len(filenames) == 0:
            text_to_speech("No attendance files found")
            return

        # ✅ Read files
        df_list = []
        for f in filenames:
            try:
                df_list.append(pd.read_csv(f))
            except:
                continue

        if len(df_list) == 0:
            text_to_speech("Error reading attendance files")
            return

        # ✅ Merge all data
        newdf = df_list[0]
        for i in range(1, len(df_list)):
            newdf = pd.merge(newdf, df_list[i], how="outer")

        newdf.fillna(0, inplace=True)

        # ✅ FIX: Select only numeric date columns (1/0 attendance flags).
        # Skips string columns like Time, Date, Subject that were added in automaticAttedance.py.
        # Old code used iloc[i, 2:] which crashed when non-numeric columns were present.
        non_attendance_cols = {"Enrollment", "Name", "Time", "Date", "Subject"}
        date_cols = [c for c in newdf.columns
                     if c not in non_attendance_cols and pd.api.types.is_numeric_dtype(newdf[c])]

        # ✅ Calculate attendance safely
        attendance_list = []

        for i in range(len(newdf)):
            if date_cols:
                values = newdf.loc[newdf.index[i], date_cols]
                percentage = int(round(values.mean() * 100))
            else:
                percentage = 0
            attendance_list.append(str(percentage) + "%")

        newdf["Attendance"] = attendance_list

        # ✅ Save file
        output_file = os.path.join(folder_path, "attendance.csv")
        newdf.to_csv(output_file, index=False)

        # ✅ Show in GUI (Toplevel, not Tk)
        root = tk.Toplevel()
        root.title("Attendance of " + Subject)
        root.configure(bg="#1f2937")

        with open(output_file, newline="") as file:
            reader = csv.reader(file)

            for r, row in enumerate(reader):
                for c, val in enumerate(row):

                    # Header styling
                    if r == 0:
                        bg = "#111827"
                        fg = "#00ffcc"
                        font_style = ("Arial", 12, "bold")
                    else:
                        bg = "#1f2937"
                        fg = "white"
                        font_style = ("Arial", 12)

                    tk.Label(
                        root,
                        text=val,
                        width=12,
                        height=1,
                        bg=bg,
                        fg=fg,
                        font=font_style,
                        relief="ridge",
                        bd=1
                    ).grid(row=r, column=c, padx=1, pady=1)

        print(newdf)

    # -------- GUI -------- #

    subject = tk.Toplevel()
    subject.title("Subject")
    subject.geometry("400x250")
    subject.configure(bg="#1f2937")

    tk.Label(
        subject,
        text="Enter Subject Name",
        font=("Arial", 16),
        bg="#1f2937",
        fg="white"
    ).pack(pady=20)

    tx = tk.Entry(
        subject,
        font=("Arial", 16),
        bg="#111827",
        fg="white",
        insertbackground="white"
    )
    tx.pack()

    tk.Button(
        subject,
        text="View Attendance",
        command=calculate_attendance,
        font=("Arial", 14),
        bg="#111827",
        fg="#00ffcc"
    ).pack(pady=20)