from fastapi import FastAPI
from .database import Base, engine
from .routes import users, agents, generate

# Cria tabelas automaticamente no Supabase (Postgres)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI + Supabase")

app.include_router(users.router)
app.include_router(agents.router)
app.include_router(generate.router)

@app.get("/")
def root():
    return {"message": "API rodando com FastAPI e Supabase!"}