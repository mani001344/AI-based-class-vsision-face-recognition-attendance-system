from tkinter import *
import os
from PIL import ImageTk, Image
import pyttsx3

# project module
import show_attendance
import takeImage
import trainImage
import automaticAttedance


# ───────────────── TEXT TO SPEECH ─────────────────
def text_to_speech(user_text):
    engine = pyttsx3.init()
    engine.say(user_text)
    engine.runAndWait()


# ───────────────── PATHS ─────────────────
haarcasecade_path = "haarcascade_frontalface_default.xml"
trainimagelabel_path = "./TrainingImageLabel/Trainner.yml"
trainimage_path = "./TrainingImage"
studentdetail_path = "./StudentDetails/studentdetails.csv"
attendance_path = "Attendance"

os.makedirs(trainimage_path, exist_ok=True)


# ───────────────── MAIN WINDOW ─────────────────
window = Tk()
window.title("CLASS VISION - Face Recognition Attendance")
window.geometry("1280x720")
window.configure(bg="#0f172a")
window.resizable(False, False)


# ───────────────── ERROR SCREEN ─────────────────
def err_screen():
    sc1 = Toplevel()
    sc1.geometry("400x120")
    sc1.title("Error")
    sc1.configure(bg="#1f2937")

    Label(
        sc1,
        text="Enrollment & Name required!",
        fg="white",
        bg="#1f2937",
        font=("Arial", 14, "bold")
    ).pack(pady=20)

    Button(
        sc1,
        text="OK",
        command=sc1.destroy,
        bg="#ef4444",
        fg="white",
        font=("Arial", 12, "bold")
    ).pack()


# ───────────────── HEADER ─────────────────
header = Label(
    window,
    text="CLASS VISION",
    bg="#0f172a",
    fg="#00ffcc",
    font=("Arial", 26, "bold")
)
header.pack(pady=20)

sub = Label(
    window,
    text="Face Recognition Attendance System",
    bg="#0f172a",
    fg="white",
    font=("Arial", 12)
)
sub.pack()


# ───────────────── IMAGE LOADER ─────────────────
def load_img(path, x, y):
    img = Image.open(path)
    img = img.resize((180, 180))
    img = ImageTk.PhotoImage(img)

    lbl = Label(window, image=img, bg="#0f172a")
    lbl.image = img
    lbl.place(x=x, y=y)


load_img("UI_Image/register.png", 100, 200)
load_img("UI_Image/attendance.png", 540, 200)
load_img("UI_Image/verifyy.png", 960, 200)


# ───────────────── BUTTON STYLE ─────────────────
btn_style = {
    "font": ("Arial", 14, "bold"),
    "bg": "#1e293b",
    "fg": "white",
    "activebackground": "#00ffcc",
    "activeforeground": "black",
    "bd": 0,
    "width": 20,
    "height": 2,
    "cursor": "hand2"
}


# ───────────────── FUNCTIONS ─────────────────
def TakeImageUI():
    ImageUI = Toplevel(window)
    ImageUI.title("Register Student")
    ImageUI.geometry("700x450")
    ImageUI.configure(bg="#111827")

    Label(
        ImageUI,
        text="REGISTER STUDENT FACE",
        bg="#111827",
        fg="#00ffcc",
        font=("Arial", 18, "bold")
    ).pack(pady=20)

    def take_image():
        l1 = txt1.get()
        l2 = txt2.get()
        takeImage.TakeImage(
            l1, l2,
            haarcasecade_path,
            trainimage_path,
            message,
            err_screen,
            text_to_speech
        )
        txt1.delete(0, END)
        txt2.delete(0, END)

    def train_image():
        trainImage.TrainImage(
            haarcasecade_path,
            trainimage_path,
            trainimagelabel_path,
            message,
            text_to_speech
        )

    Label(ImageUI, text="Enrollment", bg="#111827", fg="white").pack()
    txt1 = Entry(ImageUI, font=("Arial", 14))
    txt1.pack(pady=5)

    Label(ImageUI, text="Name", bg="#111827", fg="white").pack()
    txt2 = Entry(ImageUI, font=("Arial", 14))
    txt2.pack(pady=5)

    message = Label(ImageUI, text="", bg="#111827", fg="yellow")
    message.pack(pady=10)

    Button(ImageUI, text="Take Image", command=take_image, bg="#22c55e", fg="white").pack(pady=5)
    Button(ImageUI, text="Train Image", command=train_image, bg="#3b82f6", fg="white").pack(pady=5)


def automatic_attendance():
    automaticAttedance.subjectChoose(text_to_speech)


def view_attendance():
    show_attendance.subjectchoose(text_to_speech)


# ───────────────── MAIN BUTTONS ─────────────────
Button(window, text="Register Student", command=TakeImageUI, **btn_style).place(x=100, y=450)
Button(window, text="Take Attendance", command=automatic_attendance, **btn_style).place(x=520, y=450)
Button(window, text="View Attendance", command=view_attendance, **btn_style).place(x=920, y=450)

Button(
    window,
    text="EXIT",
    command=window.destroy,
    font=("Arial", 14, "bold"),
    bg="#ef4444",
    fg="white",
    bd=0,
    width=20,
    height=2,
    cursor="hand2"
).place(x=520, y=600)


window.mainloop()