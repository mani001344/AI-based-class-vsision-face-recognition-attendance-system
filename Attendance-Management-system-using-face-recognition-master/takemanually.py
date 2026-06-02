import tkinter as tk
import os
import pandas as pd
import datetime
import time
import subprocess

ts = time.time()
Date = datetime.datetime.fromtimestamp(ts).strftime("%Y_%m_%d")
timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
Time = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
Hour, Minute, Second = timeStamp.split(":")
d = {}
index = 0


def manually_fill():
    global sb
    # FIX 1: Toplevel instead of Tk() — avoids second root window conflict
    sb = tk.Toplevel()
    sb.title("Enter subject name...")
    sb.geometry("580x320")
    sb.configure(background="snow")

    # ── inner error dialogs ────────────────────────────────────────────────────

    def err_screen_for_subject():
        # FIX 2: Toplevel instead of Tk()
        ec = tk.Toplevel(sb)
        ec.geometry("300x100")
        ec.title("Warning!!")
        ec.configure(background="snow")
        tk.Label(
            ec,
            text="Please enter subject name!!!",
            fg="red",
            bg="white",
            font=("times", 16, "bold"),   # FIX 3: removed stray spaces in " bold "
        ).pack()
        tk.Button(
            ec,
            text="OK",
            command=ec.destroy,           # FIX 4: lambda-free — just pass ec.destroy directly
            fg="black",
            bg="lawn green",
            width=9,
            height=1,
            activebackground="Red",
            font=("times", 15, "bold"),
        ).place(x=90, y=50)

    # ── fill_attendance ────────────────────────────────────────────────────────

    def fill_attendance():
        global subb
        subb = SUB_ENTRY.get()

        if subb == "":
            err_screen_for_subject()
            return   # FIX 5: early return so we don't proceed with empty subject

        sb.destroy()

        # FIX 6: Toplevel instead of Tk()
        MFW = tk.Toplevel()
        MFW.title("Manually attendance of " + str(subb))
        MFW.geometry("880x470")
        MFW.configure(background="snow")

        def err_screen1():
            # FIX 7: Toplevel instead of Tk(); no global needed
            errsc2 = tk.Toplevel(MFW)
            errsc2.geometry("330x100")
            errsc2.title("Warning!!")
            errsc2.configure(background="snow")
            tk.Label(
                errsc2,
                text="Please enter Student & Enrollment!!!",
                fg="red",
                bg="white",
                font=("times", 16, "bold"),
            ).pack()
            tk.Button(
                errsc2,
                text="OK",
                command=errsc2.destroy,   # FIX 8: pass destroy directly
                fg="black",
                bg="lawn green",
                width=9,
                height=1,
                activebackground="Red",
                font=("times", 15, "bold"),
            ).place(x=90, y=50)

        def testVal(inStr, acttyp):
            if acttyp == "1":
                if not inStr.isdigit():
                    return False
            return True

        # ── labels ─────────────────────────────────────────────────────────────

        tk.Label(
            MFW, text="Enter Enrollment", width=15, height=2,
            fg="white", bg="blue2", font=("times", 15, "bold"),
        ).place(x=30, y=100)

        tk.Label(
            MFW, text="Enter Student name", width=15, height=2,
            fg="white", bg="blue2", font=("times", 15, "bold"),
        ).place(x=30, y=200)

        # ── entries ────────────────────────────────────────────────────────────

        ENR_ENTRY = tk.Entry(
            MFW, width=20, validate="key",
            bg="yellow", fg="red", font=("times", 23, "bold"),
        )
        # FIX 9: correct validatecommand registration
        vcmd = (ENR_ENTRY.register(testVal), "%P", "%d")
        ENR_ENTRY.config(validatecommand=vcmd)
        ENR_ENTRY.place(x=290, y=105)

        STUDENT_ENTRY = tk.Entry(
            MFW, width=20, bg="yellow", fg="red", font=("times", 23, "bold"),
        )
        STUDENT_ENTRY.place(x=290, y=205)

        # ── data logic ─────────────────────────────────────────────────────────

        def enter_data_DB():
            global index, d
            ENROLLMENT = ENR_ENTRY.get()
            STUDENT = STUDENT_ENTRY.get()

            if ENROLLMENT == "" or STUDENT == "":   # FIX 10: combined check
                err_screen1()
                return  # FIX 11: early return

            d[index] = {"Enrollment": ENROLLMENT, "Name": STUDENT, Date: 1}
            index += 1   # FIX 12: simplified — both branches were identical
            ENR_ENTRY.delete(0, "end")
            STUDENT_ENTRY.delete(0, "end")
            print(d)

        def create_csv():
            if not d:   # FIX 13: guard against empty data dict
                Notifi.configure(
                    text="No data to save!",
                    bg="red", fg="white", width=33,
                    font=("times", 19, "bold"),
                )
                Notifi.place(x=180, y=380)
                return

            # FIX 14: ensure output directory exists before writing
            out_dir = "Attendance(Manually)"
            os.makedirs(out_dir, exist_ok=True)

            # FIX 15: transpose so each row = one student record
            df = pd.DataFrame(d).T

            csv_name = os.path.join(
                out_dir,
                f"{subb}_{Date}_{Hour}-{Minute}-{Second}.csv"   # FIX 16: use os.path.join + f-string
            )
            df.to_csv(csv_name, index=False)   # FIX 17: index=False avoids extra index column

            Notifi.configure(
                text="CSV created Successfully",
                bg="Green", fg="white", width=33,
                font=("times", 19, "bold"),
            )
            Notifi.place(x=180, y=380)

        # ── notification label ─────────────────────────────────────────────────

        Notifi = tk.Label(
            MFW, text="", bg="snow", fg="white",
            width=33, height=2, font=("times", 19, "bold"),
        )

        # ── buttons ────────────────────────────────────────────────────────────

        tk.Button(
            MFW, text="Clear", command=lambda: ENR_ENTRY.delete(0, "end"),
            fg="black", bg="deep pink", width=10, height=1,
            activebackground="Red", font=("times", 15, "bold"),
        ).place(x=690, y=100)

        tk.Button(
            MFW, text="Clear", command=lambda: STUDENT_ENTRY.delete(0, "end"),
            fg="black", bg="deep pink", width=10, height=1,
            activebackground="Red", font=("times", 15, "bold"),
        ).place(x=690, y=200)

        tk.Button(
            MFW, text="Enter Data", command=enter_data_DB,
            fg="black", bg="lime green", width=20, height=2,
            activebackground="Red", font=("times", 15, "bold"),
        ).place(x=170, y=300)

        tk.Button(
            MFW, text="Convert to CSV", command=create_csv,
            fg="black", bg="red", width=20, height=2,
            activebackground="Red", font=("times", 15, "bold"),
        ).place(x=570, y=300)

        def open_attendance_folder():
            # FIX 18: use cross-platform folder open instead of hardcoded Windows path
            folder = os.path.abspath("Attendance(Manually)")
            if os.path.exists(folder):
                if os.name == "nt":   # Windows
                    subprocess.Popen(f'explorer "{folder}"')
                else:                 # macOS / Linux
                    subprocess.Popen(["xdg-open", folder])
            else:
                Notifi.configure(
                    text="Folder not found!",
                    bg="red", fg="white", width=33,
                    font=("times", 19, "bold"),
                )
                Notifi.place(x=180, y=380)

        tk.Button(
            MFW, text="Check Sheets", command=open_attendance_folder,
            fg="black", bg="lawn green", width=12, height=1,
            activebackground="Red", font=("times", 14, "bold"),
        ).place(x=730, y=410)

        MFW.mainloop()

    # ── subject chooser UI ─────────────────────────────────────────────────────

    tk.Label(
        sb, text="Enter Subject", width=15, height=2,
        fg="white", bg="blue2", font=("times", 15, "bold"),
    ).place(x=30, y=100)

    SUB_ENTRY = tk.Entry(
        sb, width=20, bg="yellow", fg="red", font=("times", 23, "bold"),
    )
    SUB_ENTRY.place(x=250, y=105)

    tk.Button(
        sb, text="Fill Attendance", command=fill_attendance,
        fg="white", bg="deep pink", width=20, height=2,
        activebackground="Red", font=("times", 15, "bold"),
    ).place(x=250, y=160)

    sb.mainloop()