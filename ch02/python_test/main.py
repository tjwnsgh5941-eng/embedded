from person import Person

if __name__ == "__main__":
    alice = Person("Alice", 30)
    print(alice.greet())
    alice.age_up()
    print(alice.age)