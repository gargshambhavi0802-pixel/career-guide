import json
import os
import secrets
from html import escape
from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from database import (save_result, get_results, create_user, check_user,
                      save_profile, get_profile)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.middleware("http")
async def require_login(request: Request, call_next):
    path = request.url.path
    public = path in ["/", "/login", "/signup"] or path.startswith("/static")
    if not public and "email" not in request.session:
        return RedirectResponse("/login", status_code=303)
    return await call_next(request)

app.add_middleware(SessionMiddleware, secret_key=os.environ.get("SECRET_KEY") or secrets.token_hex(32))

MAX_ATTEMPTS = 3

TIPS = {
    "maths": "Practise 10 questions daily and note your mistakes.",
    "logic": "Solve one puzzle set daily.",
    "english": "Read for 15 minutes daily and note new words.",
    "stats": "Revise mean, median and mode using real data.",
}

def load(filename):
    with open(filename, encoding="utf-8") as file:
        return json.load(file)

def page(content, size=""):
    return f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Career Guide</title>
<link rel="stylesheet" href="/static/style.css?v=3"></head>
<body><div class="card {size}">{content}</div></body></html>'''

def auth_page(title, button, extra, other_link):
    return f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} - Career Guide</title>
<link rel="stylesheet" href="/static/auth.css"></head>
<body>
<a class="brand" href="/"><span class="logo">CG</span> Career Guide</a>
<div class="box">
<h1>{title}</h1>
<form method="post">
<input type="email" name="email" placeholder="Email" required>
<input type="password" name="password" placeholder="Password" {extra} required>
<button>{button}</button>
</form>
<p>{other_link}</p>
</div></body></html>'''

def go(path):
    return RedirectResponse(path, status_code=303)

def no_attempts_left(email):
    return len(get_results(email)) >= MAX_ATTEMPTS

def limit_page():
    return HTMLResponse(page("<h1>You have used all 3 attempts</h1><a href='/dashboard'>Back</a>"))

@app.get("/")
def home():
    return FileResponse("index.html")

# ---------- sign up, log in, log out ----------
@app.get("/signup", response_class=HTMLResponse)
def signup_page():
    return auth_page("Sign up", "Create account", 'minlength="8"',
                     'Already have an account? <a href="/login">Log in</a>')

@app.post("/signup")
def signup(request: Request, email: str = Form(), password: str = Form()):
    if len(password) < 8 or not create_user(email, password):
        return HTMLResponse(page("<h1>Could not sign up</h1><a href='/signup'>Try again</a>"))
    request.session["email"] = email.strip().lower()
    return go("/dashboard")

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return auth_page("Log in", "Log in", "",
                     'New here? <a href="/signup">Sign up</a>')

@app.post("/login")
def login(request: Request, email: str = Form(), password: str = Form()):
    if not check_user(email, password):
        return HTMLResponse(page("<h1>Wrong email or password</h1><a href='/login'>Try again</a>"))
    request.session["email"] = email.strip().lower()
    return go("/dashboard")

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return go("/")

# ---------- details (asked once) and dashboard ----------
@app.get("/form")
def form_page():
    return FileResponse("form.html")

@app.post("/start")
def save_details(request: Request, name: str = Form(), level: str = Form(),
                 stream: str = Form(), interest: str = Form()):
    save_profile(request.session["email"], name, level, stream, interest)
    return go("/dashboard")

@app.get("/dashboard")
def dashboard(request: Request):
    email = request.session["email"]
    profile = get_profile(email)
    if profile is None:
        return go("/form")
    name, level = profile[0], profile[1]
    rows = get_results(email)[::-1]   # oldest first

    graphs, scripts = "", ""
    if level == "12":
        step = "<p>Click <b>Take test</b> to choose your subjects and see entrance exams.</p>"
    elif not rows:
        graphs = '''<div class="panel"><h3>Latest test</h3><p>No test yet</p></div>
<div class="panel"><h3>Your progress</h3><p>No test yet</p></div>'''
        step = "<p>Take your first test to discover your strengths.</p>"
    else:
        data = json.dumps([{"scores": json.loads(row[1])} for row in rows])
        graphs = '''<div class="panel"><h3>Latest test</h3><canvas id="latest"></canvas></div>
<div class="panel"><h3>Your progress</h3><canvas id="progress"></canvas></div>'''
        scripts = f'''<script type="application/json" id="data">{data}</script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script src="/static/dashboard.js"></script>'''
        latest = json.loads(rows[-1][1])
        weakest = min(latest, key=latest.get)
        left = max(0, MAX_ATTEMPTS - len(rows))
        step = f'''<p>Focus on <b>{weakest.title()}</b> ({latest[weakest]}%). {TIPS[weakest]}</p>
<p>Attempts left: <b>{left}</b></p>'''

    return HTMLResponse(f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard - Career Guide</title>
<link rel="stylesheet" href="/static/dashboard.css"></head>
<body>
<aside>
<div class="top">
<span class="brand">Career Guide</span>
<button class="toggle" aria-label="Menu" onclick="document.body.classList.toggle('closed')">☰</button>
</div>
<nav>
<a class="active" href="/dashboard"> <span>Dashboard</span></a>
<a href="/take-test"> <span>Take test</span></a>
<a href="/my-results"> <span>My results</span></a>
<a href="/suggestions"> <span>Suggestions</span></a>
<a class="bottom" href="/form"> <span>My profile</span></a>
<a href="/logout"> <span>Log out</span></a>
</nav>
</aside>
<main>
<h1>Hello {escape(name)}</h1>
<div class="graphs">{graphs}</div>
<div class="panel"><h3>Your next step</h3>{step}</div>
</main>
{scripts}
</body></html>''')

# ---------- test ----------
@app.get("/take-test")
def take_test(request: Request):
    email = request.session["email"]
    profile = get_profile(email)
    if profile is None:
        return go("/form")
    name, level, stream, interest = profile
    if level == "12":
        subjects = ["physics", "chemistry", "maths", "biology", "english",
                    "computer science", "multimedia", "physical education",
                    "accountancy", "business studies", "economics",
                    "history", "political science", "geography", "psychology"]
        boxes = "".join(
            f'<label><input type="checkbox" name="subjects" value="{s}"> {s.title()}</label><br>'
            for s in subjects)
        return HTMLResponse(page(f'''<h1>Select your 5 or 6 subjects</h1>
<form action="/exams" method="post">
<input type="hidden" name="interest" value="{escape(interest)}">
<div class="rules">{boxes}</div><button>Show my options</button></form>'''))
    if no_attempts_left(email):
        return limit_page()
    return HTMLResponse(page('''<h1>Rules and instructions</h1>
<ul class="rules">
<li>Sections: Maths, Logic, English, Stats</li>
<li>Time: 1 hour 30 minutes</li>
<li>You can take the test at most 3 times</li>
<li>Harder questions carry more points</li>
<li>The test submits itself when time ends</li>
<li>Do not refresh or close the page</li>
</ul>
<form action="/pay" method="post">
<label><input type="checkbox" required> I agree to all the rules and conditions</label>
<button>Continue</button></form>'''))

@app.post("/pay", response_class=HTMLResponse)
def pay():
    return page('''<h1>Test fee: ₹50</h1><p>Demo only. No money is taken.</p>
<form action="/test" method="post"><button>Pay ₹50 (demo) and start</button></form>''')

@app.post("/test", response_class=HTMLResponse)
def test():
    slides, palette, i = "", "", 0
    for section, questions in load("questions.json").items():
        palette += f"<h4>{section.title()}</h4>"
        for n, item in enumerate(questions):
            key = f"{section}_{n}"
            slides += f'<div class="slide" hidden><h3>{section.title()}: Question {i+1}</h3><p>{escape(item["q"])}</p>'
            for option in item["options"]:
                slides += f'<label class="option"><input type="radio" name="{key}" value="{option[0]}">{escape(option)}</label>'
            slides += '<label><input type="checkbox" class="review">Mark for review</label></div>'
            palette += f'<button type="button" class="box">{i+1}</button>'
            i += 1

    timer = "".join(f'<div><b id="{unit}">0</b><br>{unit.title()}</div>'
                    for unit in ["hours", "minutes", "seconds"])
    return page(f'''<form id="test" action="/result" method="post">
<div class="layout">
<div class="main">{slides}
<div class="nav">
<button type="button" id="prev">Previous</button>
<button type="button" id="next">Next</button>
<button id="finish">Submit</button>
</div></div>
<div class="side">
<div class="panel">Time left<div class="timer">{timer}</div></div>
<div class="panel">Question palette{palette}</div>
<p><small>🟩 Answered 🟪 Review 🟧 Current ⬜ Unanswered</small></p>
</div></div></form>
<script src="/static/test.js?v=3"></script>''', "exam")

# ---------- results ----------
@app.post("/result")
async def result(request: Request):
    email = request.session["email"]
    profile = get_profile(email)
    if profile is None:
        return go("/form")
    name, level, stream, interest = profile
    form = await request.form()
    percent, answers = {}, {}
    for section, questions in load("questions.json").items():
        earned = total = 0
        for n, item in enumerate(questions):
            key = f"{section}_{n}"
            answers[key] = form.get(key, "").strip().lower()
            total += item["points"]
            if answers[key] == item["ans"]:
                earned += item["points"]
        percent[section] = round(earned / total * 100)
    if no_attempts_left(email):
        return limit_page()
    result_id = save_result(email, name, stream, interest, percent, answers)
    return go(f"/done/{result_id}")

@app.get("/done/{result_id}", response_class=HTMLResponse)
def done(result_id: int):
    return page(f'''<h1>Test submitted 🎉</h1>
<a class="button" href="/review/{result_id}">See result</a>
<a class="button" href="/suggestions">See suggestions</a>
<a href="/dashboard">Dashboard</a>''')

@app.get("/review/{result_id}", response_class=HTMLResponse)
def review(request: Request, result_id: int):
    row = next((r for r in get_results(request.session["email"]) if r[0] == result_id), None)
    if row is None:
        return go("/dashboard")
    percent, answers = json.loads(row[1]), json.loads(row[2])
    summary = " | ".join(f"{s.title()}: {v}%" for s, v in percent.items())
    tips = "".join(f"<p><b>{s.title()}:</b> {TIPS[s]}</p>" for s, v in percent.items() if v < 70)
    slides, palette, i = "", "", 0
    for section, questions in load("questions.json").items():
        palette += f"<h4>{section.title()}</h4>"
        for n, item in enumerate(questions):
            mine = answers.get(f"{section}_{n}", "")
            state = "skipped" if not mine else "right" if mine == item["ans"] else "wrong"
            slides += f'<div class="slide" hidden><h3>{section.title()}: Question {i+1}</h3><p>{escape(item["q"])}</p>'
            for option in item["options"]:
                mark = "right" if option[0] == item["ans"] else "wrong" if option[0] == mine else ""
                slides += f'<div class="option {mark}">{escape(option)}</div>'
            slides += f'<p><b>Solution:</b> {escape(item.get("solution", ""))}</p></div>'
            palette += f'<button type="button" class="box {state}">{i+1}</button>'
            i += 1
    return page(f'''<h2>{summary}</h2>
<div class="layout"><div class="main">{slides}
<div class="nav"><button id="prev">Previous</button><button id="next">Next</button></div>
{tips}<a href="/dashboard">Back to dashboard</a></div>
<div class="side"><div class="panel">{palette}</div></div></div>
<script src="/static/review.js"></script>''', "exam")

@app.get("/my-results", response_class=HTMLResponse)
def my_results(request: Request):
    html = "<h1>My results</h1>"
    for result_id, scores, answers, created in get_results(request.session["email"]):
        html += f'<a class="button" href="/review/{result_id}">{created}</a>'
    return page(html + "<a href='/dashboard'>Back</a>")

@app.get("/suggestions", response_class=HTMLResponse)
def suggestions(request: Request):
    rows = get_results(request.session["email"])
    if not rows:
        return page("<h1>Take a test first</h1><a href='/dashboard'>Back</a>")
    name, level, stream, interest = get_profile(request.session["email"])
    percent = json.loads(rows[0][1])
    matches = []
    for course in load("courses.json"):
        if course["level"] == "10":
            match = sum(percent[s] * w * 0.6 for s, w in course["weights"].items())
            match += 25 * (interest == course["interest"]) + 15 * (stream in course["streams"])
            matches.append((round(match), course["name"]))
    info = load("info.json")
    html = "<h1>Your stream suggestions</h1>"
    for match, course_name in sorted(matches, reverse=True)[:3]:
        steps = "".join(f"<li>{step}</li>" for step in info.get(course_name, []))
        html += f'<div class="suggestion"><h3>{course_name}: {match}/100</h3><ol>{steps}</ol></div>'
    return page(html + "<p><small>Suggestions only. Talk to a counsellor too.</small></p><a href='/dashboard'>Back</a>")

@app.post("/exams", response_class=HTMLResponse)
def show_exams(interest: str = Form(), subjects: list[str] = Form(default=[])):
    if len(subjects) not in [5, 6]:
        return page("<h1>Please select 5 or 6 subjects</h1><p>Press your browser's Back button.</p>")
    html = "<h1>Exams you can look at</h1>"
    for exam in load("exams.json"):
        if all(s in subjects for s in exam["needs"]) and interest in exam["interests"]:
            html += f'''<div class="suggestion"><h3>{exam["exam"]}</h3>
<p>Courses: {exam["courses"]}</p>
<a href="{exam["practice"]}" target="_blank">Practice here</a></div>'''
    html += "<p><small>Check the latest eligibility on the official website.</small></p>"
    html += "<a class='button' href='/dashboard'>Back to dashboard</a>"
    return page(html)