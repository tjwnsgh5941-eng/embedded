from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk

class ImageViewer():
    def __init__(self):
        self.root = Tk()
        self.root.title("Image Viewer")
        self.root.geometry('1000x800')
        self.button = Button(self.root, text="open image", command=self.file_open)
        self.button.pack()
        self.image_view = Label(self.root)
        self.image_view.pack()

    def file_open(self):
        filename = filedialog.askopenfilename(initialdir="./",
                                              title="select image file",
                                              filetypes=(("Image Files", "*.jpg *.jpeg *.png *.gif *.bmp"),
                                                         ("all files", "*.*")))
        if not filename:
            return
        img = Image.open(filename)
        img.thumbnail((800, 600))
        self.image = ImageTk.PhotoImage(img)
        self.image_view.configure(image=self.image)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ImageViewer()
    app.run()