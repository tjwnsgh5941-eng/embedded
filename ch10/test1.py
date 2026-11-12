from tkinter import *

class ImageViewer():
    def __init__(self):
        self.root = Tk()
        self.root.title("Image Viewer")
        self.root.geometry('1000x800')
        self.image = PhotoImage(file="/home/junho/picture.png") 
        self.img = Label(self.root, image=self.image)
        self.img.pack()

    def run(self):
        self.root.mainloop()
        
if __name__ == "__main__":
    app = ImageViewer()
    app.run()