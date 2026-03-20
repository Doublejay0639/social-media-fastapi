from fastapi import FastAPI
from .database import engine
from .routers import posts, users, auth, votes
from . import models
from fastapi.middleware.cors import CORSMiddleware
# from .config import settings


#models.Base.metadata.create_all(bind=engine)Look at all my database models and create the corresponding tables in the database if they don’t already exist. it's no longer needed cos alembic is doing its work now

app = FastAPI()

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(votes.router)


@app.get("/")
def root():
    return {"message": "Welcome"}