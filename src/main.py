from fastapi import FastAPI
from database.database import engine, Base
from routers import auth_router, conta_router, operacoes_router

app = FastAPI(title="Sistema Bancário API", version="1.0.0")

# Incluir routers
app.include_router(auth_router.router)
app.include_router(conta_router.router)
app.include_router(operacoes_router.router)

# Criar tabelas ao iniciar
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {
        "message": "Bem-vindo ao Sistema Bancário API",
        "docs": "/docs",
        "redoc": "/redoc"
    }