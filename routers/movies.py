from fastapi import FastAPI, Body, Path, Query, Request, HTTPException, Depends #el path y query son para validar los datos de entrada
from fastapi.responses import HTMLResponse , JSONResponse #HTMLResponse para retornar HTML y JSONResponse para retornar JSON
from pydantic import BaseModel , Field     #el field va para validar datos con pydantic
from typing import Optional

from fastapi.security import HTTPBearer

from models.movie import Movie as ModelMovie
from fastapi.encoders import jsonable_encoder
from fastapi import APIRouter

routerMovie = APIRouter()

class movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(default="Titulo de la pelicula",min_length=5, max_length=60)
    overview: str = Field(default="Descripcion de la pelicula ",min_length=15, max_length=60)
    year: int = Field(default=2025)
    rating: float = Field( ge=1, le=10.0)
    category: str = Field(min_length=3, max_length=100, default="Aqui va la categoria")

class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data = validateToken(auth.credentials)
        if data['email'] != 'mateokit@hotmail.com':
            raise HTTPException(status_code=403, detail="No tienes permiso para acceder a este recurso")
 



@routerMovie.get("/movies",tags=["Películas"],dependencies=[Depends(BearerJWT())])
def get_movies():
    db = session()
    data = db.query(ModelMovie).all()
    return JSONResponse(content=jsonable_encoder(data))

@routerMovie.get("/movies/{id}", tags=["Películas"])
def get_movie(id: int = Path(ge=1, le=100, description="ID de la película a buscar")):
    db = session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
       return JSONResponse(status_code=404, content={"message": "Película no encontrada"})
    return JSONResponse(status_code=200, content=jsonable_encoder(data))

@routerMovie.get("/movies/", tags=["Películas"])
def get_movies_by_category(category: str = Query(min_length=3, max_length=100)):
    db = session()
    data = db.query(ModelMovie).filter(ModelMovie.category == category).all()
    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@routerMovie.post("/movies", tags=["Películas"], status_code=201)
def create_movie(movie: movie):
    db = session()
    new_movie = ModelMovie(**movie.dict())
    db.add(new_movie)
    db.commit()
    return JSONResponse(content={'message': 'Película creada correctamente', 'movie': [movie.dict() for m in movie]})
#modifica la pelicula
@routerMovie.put("/movies/{id}", tags=["Películas"], status_code=200)
def update_movie(id: int, movie: movie):
    db = session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={"message": "Película no encontrada"})
    data.title = movie.title
    data.overview = movie.overview
    data.year = movie.year
    data.rating = movie.rating
    data.category = movie.category
    db.commit()
    return JSONResponse(content={'message': 'Película actualizada correctamente'})
    

# elimina la pelicula
@routerMovie.delete("/movies/{id}", tags=["Películas"], status_code=200)
def delete_movie(id: int):
    db = session()
    data = db.query(ModelMovie).filter(ModelMovie.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={"message": "Película no encontrada"})
    db.delete(data)
    db.commit()
    return JSONResponse(content= {"message": "se elimino la pelicula correctamente", 'data': jsonable_encoder(data)})
    