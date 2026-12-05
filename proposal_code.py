name = "Her Name"

print(f"""
Dearest {name},

From the moment you entered my life, everything just... clicked.
You make every single day brighter, and I can't imagine a future without you in it.

So, I have one question for you.

Will you marry me?
""")

answered = input("(Enter 'yes' or 'no'): ").strip().lower()

if answered == 'yes':
    print("\nYou've made me the happiest person in the world!")
else:
    print("\nI respect your feelings, and you will always be special to me.")
