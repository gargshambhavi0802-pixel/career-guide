import json

def ask(prompt, allowed):
    while True:
        reply = input(prompt).strip().lower()
        if reply in allowed:
            return reply
        print("Please type one of:", ", ".join(allowed))

name = input("What is your name? ")
level = ask("Which class are you in? (10/12) ", ["10", "12"])
if level == "12":
    all_subjects = ["physics", "chemistry", "maths", "biology", "english",
                    "computer science", "multimedia", "physical education",
                    "accountancy", "business studies", "economics",
                    "history", "political science", "geography", "psychology"]

    for number, subject in enumerate(all_subjects, start=1):
        print(number, subject)

    numbers = [str(n) for n in range(1, len(all_subjects) + 1)]
    count = int(ask("How many subjects do you have? (5/6) ", ["5", "6"]))

    subjects = []
    while len(subjects) < count:
        choice = int(ask(f"Number of subject {len(subjects) + 1}: ", numbers))
        subject = all_subjects[choice - 1]
        if subject in subjects:
            print("You already added that.")
        else:
            subjects.append(subject)

    print("Your subjects:", ", ".join(subjects))

    interest = ask("What do you like? (computers/biology/business/art) ",
                   ["computers", "biology", "business", "art"])

    with open("exams.json") as file:
        exams = json.load(file)

    print("\nExams you can look at")
    for exam in exams:
        has_subjects = all(s in subjects for s in exam["needs"])
        if has_subjects and interest in exam["interests"]:
            print("\n" + exam["exam"], "-", exam["courses"])
            print("Practice:", exam["practice"])

    print("\nCheck the latest eligibility on the official website before applying.")
    raise SystemExit
streams = ["pcm", "pcb", "commerce", "arts"]

if level == "10":
    stream = ask("Which stream interests you? (pcm/pcb/commerce/arts/unsure) ", streams + ["unsure"])
else:
    stream = ask("Which stream did you have in 11th and 12th? (pcm/pcb/commerce/arts) ", streams)

interest = ask("What do you like? (computers/biology/business/art) ",
               ["computers", "biology", "business", "art"])
hard = input("Which subject do you find the hardest? ")

with open("questions.json") as file:
    sections = json.load(file)

percent = {}
for section, questions in sections.items():
    print("\n=====", section.upper(), "SECTION =====")
    correct = 0
    for item in questions:
        print("\n" + item["q"])
        for option in item.get("options", []):
            print(option)
        if input("Your answer: ").strip().lower() == item["ans"]:
            correct = correct + 1
    percent[section] = round(correct / len(questions) * 100)

print("\nYour result,", name)
for section, value in percent.items():
    print(section, value, "% -", "strong" if value >= 70 else "needs practice")

with open("courses.json") as file:
    courses = json.load(file)

results = []
for course in courses:
    if course["level"] != level:
        continue
    if level == "12" and stream not in course["streams"]:
        continue

    match = 0
    for subject, weight in course["weights"].items():
        match = match + percent[subject] * weight * 0.6

    if level == "10":
        if interest == course["interest"]:
            match = match + 25
        if stream in course["streams"]:
            match = match + 15
    elif interest == course["interest"]:
        match = match + 40

    results.append((round(match), course["name"]))

results.sort(reverse=True)

print("\nSuggestions for you")
for match, course_name in results[:3]:
    print(course_name, "- match score:", match)

tips = {
    "maths": "Practise 10 questions daily and note your mistakes.",
    "logic": "Solve one puzzle set daily.",
    "english": "Read for 15 minutes daily and note new words.",
    "stats": "Revise mean, median and mode, then practise with real data.",
}

print("\nHow to improve")
for section, value in percent.items():
    if value < 70:
        print(section, ":", tips[section])