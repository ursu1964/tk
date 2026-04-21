from fastapi import FastAPI

app = FastAPI(title="Ticket Analytics Platform")

@app.get("/")
def root():
    return {"status": "ok"}
