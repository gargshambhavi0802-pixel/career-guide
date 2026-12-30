import os
import secrets
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from database import save_result, create_user, check_user, get_results
import json
from html import escape
from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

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

def load(filename):
    with open(filename) as file:
        return json.load(file)

def page(content, size=""):
    return f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Career Guide</title>
<link rel="stylesheet" href="/static/style.css"></head>
<body><div class="card {size}">{content}</div></body></html>'''

def hidden(data):
    return "".join(f'<input type="hidden" name="{k}" value="{escape(str(v))}">' for k, v in data.items())

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/form")
def form_page():
    return FileResponse("form.html")

@app.post("/start", response_class=HTMLResponse)
def start(name: str = Form(), level: str = Form(), stream: str = Form(), interest: str = Form()):
    if level == "12":
                subjects = ["physics", "chemistry", "maths", "biology", "english",
                    "computer science", "multimedia", "physical education",
                    "accountancy", "business studies", "economics",
                    "history", "political science", "geography", "psychology"]
                boxes = "".join(
            f'<label><input type="checkbox" name="subjects" value="{s}"> {s.title()}</label><br>'
            for s in subjects)
                return page(f'''<h1>Select your 5 or 6 subjects</h1>
<form action="/exams" method="post">{hidden({"interest": interest})}
<div class="rules">{boxes}</div><button>Show my options</button></form>''')
    data = hidden({"name": name, "stream": stream, "interest": interest})
    return page(f'''<h1>Aptitude Test</h1>
<ul class="rules">
<li>Sections: Maths, Logic, English, Stats</li>
<li>Time: 1 hour 30 minutes</li>
<li>The test submits itself when time ends</li>
<li>Do not refresh or close the page</li>
</ul>
<form action="/pay" method="post">{data}<button>Take aptitude test</button></form>''')

@app.post("/pay", response_class=HTMLResponse)
def pay(name: str = Form(), stream: str = Form(), interest: str = Form()):
    data = hidden({"name": name, "stream": stream, "interest": interest})
    return page(f'''<h1>Test fee: ₹50</h1><p>Demo only. No money is taken.</p>
<form action="/test" method="post">{data}<button>Pay ₹50 (demo) and start</button></form>''')

@app.post("/test", response_class=HTMLResponse)
def test(name: str = Form(), stream: str = Form(), interest: str = Form()):
    slides, palette, i = "", "", 0
    for section, questions in load("questions.json").items():
        palette += f"<h4>{section.title()}</h4>"
        for n, item in enumerate(questions):
            key = f"{section}_{n}"
            slides += f'<div class="slide" hidden><h3>{section.title()}</h3><p>Q{i+1}. {escape(item["q"])}</p>'
            if "options" in item:
                for option in item["options"]:
                    slides += f'<label><input type="radio" name="{key}" value="{option[0]}">{escape(option)}</label><br>'
            else:
                slides += f'<input type="text" name="{key}" autocomplete="off">'
            slides += '<label><input type="checkbox" class="review">Mark for review</label></div>'
            palette += f'<button type="button" class="box">{i+1}</button>'
            i += 1

    data = hidden({"name": name, "stream": stream, "interest": interest})
    return page(f'''<form id="test" action="/result" method="post">{data}
<div class="layout">
<div class="main"><h2 id="timer"></h2>{slides}
<div class="nav"><button type="button" id="next">Next</button></div></div>
<div class="side">{palette}<button id="finish">Submit test</button></div>
</div></form>
<script src="/static/test.js"></script>''', "wide")

TIPS = {
    "maths": "Practise 10 questions daily and note your mistakes.",
    "logic": "Solve one puzzle set daily.",
    "english": "Read for 15 minutes daily and note new words.",
    "stats": "Revise mean, median and mode using real data.",
}

@app.post("/result", response_class=HTMLResponse)
async def result(request: Request):
    answers = await request.form()

    percent = {}
    for section, questions in load("questions.json").items():
        correct = sum(answers.get(f"{section}_{n}", "").strip().lower() == item["ans"]
                      for n, item in enumerate(questions))
        percent[section] = round(correct / len(questions) * 100)
    
    save_result(request.session["email"], answers["name"], answers["stream"], answers["interest"], percent)
    matches = []
    for course in load("courses.json"):
        if course["level"] != "10":
            continue
        match = sum(percent[s] * w * 0.6 for s, w in course["weights"].items())
        reasons = [f"good score in {s}" for s in course["weights"] if percent[s] >= 70]
        if answers["interest"] == course["interest"]:
            match += 25
            reasons.append("matches your interest")
        if answers["stream"] in course["streams"]:
            match += 15
            reasons.append("it is the stream you like")
        matches.append((round(match), course["name"], reasons))
    matches.sort(reverse=True)

    html = f"<h1>Result for {escape(answers['name'])}</h1><h2>Your scores</h2>"
    for section, value in percent.items():
        label = "Strong" if value >= 70 else "Needs practice"
        html += f"<p>{section.title()}: {value}% ({label})</p><progress value='{value}' max='100'></progress>"

    info = load("info.json")
    html += "<h2>Top streams for you</h2>"
    for match, name, reasons in matches[:3]:
        why = ", ".join(reasons) or "another option to explore"
        steps = "".join(f"<li>{step}</li>" for step in info.get(name, []))
        html += f"""<div class="suggestion"><h3>{name}: {match}/100</h3>
<p>Why: {why}</p>
<details><summary>See roadmap</summary><ol>{steps}</ol></details></div>"""

    weak = [s for s in percent if percent[s] < 70]
    if weak:
        html += "<h2>How to improve</h2>"
        for section in weak:
            html += f"<p><b>{section.title()}:</b> {TIPS[section]}</p>"

    html += "<p><small>These are suggestions only. Talk to your parents, teachers or a counsellor before deciding.</small></p>"
    html += "<a class='button' href='/my-results'>My results</a>"
    return page(html)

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

    html += "<p><small>Check the latest eligibility on the official website before applying.</small></p>"
    return page(html)

@app.get("/signup", response_class=HTMLResponse)
def signup_page():
    return page('''<h1>Sign up</h1><form action="/signup" method="post">
<input type="email" name="email" placeholder="Email" required>
<input type="password" name="password" placeholder="Password (8+ characters)" minlength="8" required>
<button>Create account</button></form>''')

@app.post("/signup")
def signup(request: Request, email: str = Form(), password: str = Form()):
    if len(password) < 8 or not create_user(email, password):
        return HTMLResponse(page("<h1>Could not sign up</h1><p>Use a new email and 8+ characters.</p><a href='/signup'>Try again</a>"))
    request.session["email"] = email.strip().lower()
    return RedirectResponse("/dashboard", status_code=303)

@app.get("/login", response_class=HTMLResponse)
def login_page():
    return page('''<h1>Log in</h1><form action="/login" method="post">
<input type="email" name="email" placeholder="Email" required>
<input type="password" name="password" placeholder="Password" required>
<button>Log in</button></form>''')

@app.post("/login")
def login(request: Request, email: str = Form(), password: str = Form()):
    if not check_user(email, password):
        return HTMLResponse(page("<h1>Wrong email or password</h1><a href='/login'>Try again</a>"))
    request.session["email"] = email.strip().lower()
    return RedirectResponse("/dashboard", status_code=303)

@app.get("/my-results", response_class=HTMLResponse)
def my_results(request: Request):
    html = "<h1>My results</h1>"
    for name, scores, created in get_results(request.session["email"]):
        marks = ", ".join(f"{s.title()}: {v}%" for s, v in json.loads(scores).items())
        html += f"<div class='suggestion'><h3>{escape(name)}</h3><p>{created}</p><p>{marks}</p></div>"
    html += "<a class='button' href='/form'>Take another test</a><a href='/logout'>Log out</a>"
    return page(html)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return page('''<h1>Your dashboard</h1>
<div class="menu">
<a class="button" href="/form">Take test</a>
<a class="button" href="/my-results">My results</a>
<a class="button" href="/suggestions">Suggestions</a>
<a class="button" href="/logout">Log out</a>
</div>''', "wide")

@app.get("/my-results", response_class=HTMLResponse)
def results_soon():
    return page("<h1>My results</h1><p>Coming soon</p><a href='/dashboard'>Back</a>")

@app.get("/suggestions", response_class=HTMLResponse)
def suggestions_soon():
    return page("<h1>Suggestions</h1><p>Coming soon</p><a href='/dashboard'>Back</a>")

@app.get("/logout")
def sign_out(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)