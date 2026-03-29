from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, clientes, livros, reservas

app = FastAPI(title="Biblioteca Web API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(livros.router, prefix="/livros", tags=["livros"])
app.include_router(clientes.router, prefix="/clientes", tags=["clientes"])
app.include_router(reservas.router, prefix="/reservas", tags=["reservas"])


@app.get("/")
def root():
    return {"message": "Biblioteca Web API"}
