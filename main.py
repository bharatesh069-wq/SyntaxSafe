from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import database

app = FastAPI()
templates = Jinja2Templates(directory=".")
database.create_db()

def get_db():
    db = database.SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    snippets = db.query(database.Snippet).order_by(database.Snippet.id.desc()).all()
    return templates.TemplateResponse(request, "index.html", {"snippets": snippets})

@app.post("/add")
async def add(title: str = Form(...), content: str = Form(...), language: str = Form(...), db: Session = Depends(get_db)):
    db.add(database.Snippet(title=title, content=content, language=language))
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/delete/{id}")
async def delete(id: int, db: Session = Depends(get_db)):
    snippet = db.query(database.Snippet).filter(database.Snippet.id == id).first()
    if snippet:
        db.delete(snippet)
        db.commit()
    return RedirectResponse(url="/", status_code=303)