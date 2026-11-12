import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk

class ButtonFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, width=200, height=500)
        self.pack_propagate(False)
        self.button = tk.Button(self, text="frame1 button")
        self.button.pack()

class ImageFrame(tk.Frame):
    def __init__(self, master, width, height, path):
        super().__init__(master, width=width, height=height, bg="red")
        self.pack_propagate(False)
        img = Image.open(path)
        img.thumbnail((width, height))
        self.imgtk = ImageTk.PhotoImage(img)
        self.view = tk.Label(self, image=self.imgtk)
        self.view.pack(expand=True)

class ImageViewer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Image Viewer")
        self.geometry("1000x800")

        self.button_frame = ButtonFrame(self)
        self.button_frame.grid(row=0, column=0, sticky="n")
        self.image_frame = ImageFrame(self, 600, 600, "/home/junho/picture.png")
        self.image_frame.grid(row=0, column=1)

    def run(self):
        self.mainloop()

if __name__ == "__main__":
    app = ImageViewer()
    app.run()