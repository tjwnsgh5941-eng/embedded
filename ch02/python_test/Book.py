class Book:
    def __init__(self, title, author, price):
        self.title = title
        self.author = author
        self.price = price
        
    def summary(self):
        return f"Title: {self.title}, Author: {self.author}, Price: {self.price}"


if __name__ == "__main__": 
    book1 = Book("python", "jack", "25000")
    print(book1.summary())