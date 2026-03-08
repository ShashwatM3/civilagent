from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models # Important: imports models so Base metadata is populated

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Civil Agent MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

from api import projects, rooms, buildup, calculate, export

app.include_router(projects.router)
app.include_router(rooms.router)
app.include_router(buildup.router)
app.include_router(calculate.router)
app.include_router(export.router)
