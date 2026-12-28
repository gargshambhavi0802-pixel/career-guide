import json
from fastapi import Request
from fastapi.staticfiles import StaticFiles
from html import escape
from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, HTMLResponse

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/form")
def form_page():
    return FileResponse("form.html")

def page(content):
    return f'''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Career Guide</title>
<link rel="stylesheet" href="/static/style.css"></head>
<body><div class="card">{content}</div></body></html>'''

def load_questions():
    with open("questions.json") as file:
        return json.load(file)

@app.post("/start", response_class=HTMLResponse)
def start(name: str = Form(), level: str = Form()):
    if level == "12":
        return page("<h1>Class 12 page coming soon</h1>")

    html = f"<h1>All the best, {escape(name)}!</h1><form action='/result' method='post'>"
    for section, questions in load_questions().items():
        html += f"<h2>{section.title()}</h2>"
        for number, item in enumerate(questions):
            key = f"{section}_{number}"
            html += f"<div class='question'><p>{escape(item['q'])}</p>"
            if "options" in item:
                for option in item["options"]:
                    html += f"<label><input type='radio' name='{key}' value='{option[0]}' required>{escape(option)}</label><br>"
            else:
                html += f"<input name='{key}' required>"
            html += "</div>"
    html += "<button type='submit'>Submit test</button></form>"
    return page(html)

@app.post("/result", response_class=HTMLResponse)
async def result(request: Request):
    answers = await request.form()
    html = "<h1>Your result</h1>"
    for section, questions in load_questions().items():
        correct = 0
        for number, item in enumerate(questions):
            reply = answers.get(f"{section}_{number}", "")
            if reply.strip().lower() == item["ans"]:
                correct += 1
        percent = round(correct / len(questions) * 100)
        label = "strong" if percent >= 70 else "needs practice"
        html += f"<p>{section.title()}: {percent}% ({label})</p>"
    return page(html)