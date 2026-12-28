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

@app.post("/start", response_class=HTMLResponse)
def start(name: str = Form(), level: str = Form()):
    return f"<h1>Hello {escape(name)}!</h1><p>You are in Class {escape(level)}.</p>"