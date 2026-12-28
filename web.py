import json
from html import escape
from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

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
        return page("<h1>Class 12 page coming soon</h1>")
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

@app.post("/result", response_class=HTMLResponse)
async def result(request: Request):
    answers = await request.form()
    html = f"<h1>Result for {escape(answers['name'])}</h1>"
    percent = {}
    for section, questions in load("questions.json").items():
        correct = sum(answers.get(f"{section}_{n}", "").strip().lower() == item["ans"]
                      for n, item in enumerate(questions))
        percent[section] = round(correct / len(questions) * 100)
        html += f"<p>{section.title()}: {percent[section]}%</p>"

    matches = []
    for course in load("courses.json"):
        if course["level"] == "10":
            match = sum(percent[s] * w * 0.6 for s, w in course["weights"].items())
            if answers["interest"] == course["interest"]:
                match += 25
            if answers["stream"] in course["streams"]:
                match += 15
            matches.append((round(match), course["name"]))

    html += "<h2>Suggestions</h2>"
    for match, course_name in sorted(matches, reverse=True)[:3]:
        html += f"<p>{course_name}: match score {match}</p>"
    return page(html)