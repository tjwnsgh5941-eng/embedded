from tkinter import *

class ImageViewer(Tk):
    def __init__(self):
        super().__init__()
        self.title("Image Viewer")
        self.geometry('1000x800')
        self.image = PhotoImage(file="/home/junho/picture.png") 
        self.img = Label(self, image=self.image)
        self.img.pack()
        
    def run(self):
        self.mainloop()
        
if __name__ == "__main__":
    app = ImageViewer()
    app.run()