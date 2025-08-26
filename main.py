from fastapi import FastAPI  #el path y query son para validar los datos de entrada
from fastapi.responses import HTMLResponse , JSONResponse #HTMLResponse para retornar HTML y JSONResponse para retornar JSON
from pydantic import BaseModel     #el field va para validar datos con pydantic

from user_jwt import createToken, validateToken

from Bd.database import engine, Base
from routers.movies import routerMovie

app = FastAPI(
    title="My primera aplicación FastAPI",
    description="Esta es una aplicación de ejemplo para aprender FastAPI",
    version="1.0.0",

)

app.include_router(routerMovie)


Base.metadata.create_all(bind=engine)  # Crea las tablas en la base de datos si no existen





class user(BaseModel):
    email: str
    password: str



@app.post("/login", tags=["Autenticación"])
def login(user: user ):
    if user.email == 'mateokit@hotmail.com' and user.password == '1234':
        token : str = createToken(user.dict())
        print(token)
        return JSONResponse(content= {'token': token})


@app.get("/", tags=["Inicio"])
def read_root():
    return HTMLResponse ("<h2>Hola mundo</h2>")


