name = input("What is your name? ")
student_class = input("Which class are you in? (10 or 12) ")
interest = input("What do you like? (computers/biology/business/art) ")
hard = input("which subject you find the hardest? ")

print("Hello", name)
print("Class:", student_class)
print("Interest:", interest)
print("hardest subject: ", hard)

questions = [
    ["What is 15% of 200? ", "30"],
    ["What comes next: 2, 4, 8, 16, ? ", "32"],
    ["What is the opposite of 'ancient'? ", "modern"],
]

score = 0

for question, correct in questions:
    answer = input(question).strip().lower()
    if answer == correct:
        score = score + 1

print("Your score:", score, "out of", len(questions))