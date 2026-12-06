import tkinter
import customtkinter
from PIL import Image
from pathlib import Path
import pyqrcode as pqr
import png
import sys, os
import io

# macOS port: Segoe UI Black is Windows-only; fall back to a macOS font
APP_FONT = "Segoe UI Black" if sys.platform == "win32" else "Helvetica Neue"


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def qr_generator():

    qrlabel.configure(text="")  # Remove old QR codes
    qrlabel.pack()

    url = textbox.get("0.0", "end").strip()  # URL checker
    if url == "":
        qrlabel.configure(text="Use a valid URL!", text_color="red")
        qrlabel.pack()
    elif not (url.startswith("http://") or url.startswith("https://")):
        qrlabel.configure(text="Use a valid URL!", text_color="red")
        qrlabel.pack()
    else:
        if url.startswith("https://drive.google.com"):
            # https://drive.google.com/file/d/<FILE_ID>/view?usp=sharing
            if "/file/d/" in url:
                file_id = url.split("/file/d/")[1].split("/")[0]
            else:
                file_id = url
            edited_url = f"https://drive.google.com/uc?export=download&id={file_id}"
        else:
            edited_url = url

        qr_code = pqr.create(edited_url)  # QR code generator
        buffer = io.BytesIO()
        qr_code.png(buffer, scale=5)
        buffer.seek(0)

        out_path = Path.home() / "3ds-qrcode.png"
        with open(out_path, "wb") as fstream:
            fstream.write(buffer.getvalue())

        qrc = customtkinter.CTkImage(light_image=Image.open(buffer), size=(275, 275))  # Display QR code
        qrlabel.configure(text="", image=qrc)
        qrlabel.pack()


root = customtkinter.CTk()  # CustomTK Window

root.title("3DS QR Codes")
if sys.platform == "win32":  # .ico is Windows-only; macOS uses the .app bundle icon
    root.iconbitmap(resource_path("assets/icon.ico"))
root.geometry("500x600")
root.resizable(width=False, height=False)

appTitle = customtkinter.CTkLabel(
    root,
    text="3DS QR CODES",
    font=(APP_FONT, 35),
    text_color="#208097",
)
appTitle.pack(pady=5)

image = customtkinter.CTkImage(light_image=Image.open(resource_path("assets/icone-grande.png")), size=(150, 150))
label = customtkinter.CTkLabel(root, text="", image=image)
label.pack(pady=10)

frame = customtkinter.CTkFrame(root, fg_color="transparent")  # URL field
textbox = customtkinter.CTkTextbox(frame, width=350, height=20)
textbox.pack(pady=25)
paste = customtkinter.CTkButton(
    frame,
    text="Create",
    width=65,
    height=30,
    fg_color="#208097",
    command=qr_generator,
)
textbox.grid(row=0, column=0)
paste.grid(row=0, column=1, padx=10)
frame.pack()

errormsg = customtkinter.CTkLabel(root, text="")  # Error message
qrframe = customtkinter.CTkFrame(root, width=275, height=275, fg_color="transparent")
qrlabel = customtkinter.CTkLabel(qrframe, text="", image="")
qrframe.pack(pady=25)

if "--smoke-test" in sys.argv:
    root.after(2500, root.destroy)

root.mainloop()
