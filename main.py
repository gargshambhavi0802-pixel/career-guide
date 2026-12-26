name = input("What is your name? ")
student_class = input("Which class are you in? (10 or 12) ")
interest = input("What do you like? (computers/biology/business/art) ")
hard = input("which subject you find the hardest? ")

print("Hello", name)
print("Class:", student_class)
print("Interest:", interest)
print("hardest subject: ", hard)

questions = [
    {"tag": "maths", "q": "What is 15% of 200?", "ans": "30"},
    {"tag": "logic", "q": "What comes next: 2, 4, 8, 16, ?",
     "options": ["a) 20", "b) 24", "c) 32", "d) 64"], "ans": "c"},
    {"tag": "english", "q": "What is the opposite of 'ancient'?",
     "options": ["a) old", "b) modern", "c) historic", "d) past"], "ans": "b"},
    {"tag": "maths", "q": "At what simple interest rate per year will money double in 8 years? (number only)", "ans": "12.5"},
    {"tag": "maths", "q": "Convert 72 km/hr into m/s. (number only)", "ans": "20"},
]

score = {}
total = {}

for item in questions:
    print()
    print(item["q"])

    if "options" in item:
        for option in item["options"]:
            print(option)

    answer = input("Your answer: ").strip().lower()

    tag = item["tag"]
    if tag not in total:
        total[tag] = 0
        score[tag] = 0

    total[tag] = total[tag] + 1
    if answer == item["ans"]:
        score[tag] = score[tag] + 1

print()
print("Your result")

for tag in total:
    percent = round(score[tag] / total[tag] * 100)

    if percent >= 70:
        print(tag, percent, "% - strong")
    else:
        print(tag, percent, "% - needs practice")
