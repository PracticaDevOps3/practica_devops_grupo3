
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List

import logging

import os
import pymongo
from pymongo import ReturnDocument
import uuid

# Configuración logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Conexión MongoDB
mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = pymongo.MongoClient(mongo_uri)
db = client["mydatabase"]
collection = db["students"]

app = FastAPI(title="CRUD API", version="1.0.0")

# Modelos Pydantic
class EstudianteCreate(BaseModel):
    nombre: str = Field(..., min_length=3, description="Nombre del alumno")
    email: str = Field(..., min_length=3, description="Email del alumno")
    edad: int = Field(..., ge=0, description="Edad del alumno")

class EstudianteResponse(BaseModel):
    id: str
    nombre: str
    email: str
    edad: int

# GET: listar estudiantes
@app.get("/estudiantes", response_model=List[EstudianteResponse])
def listar_estudiantes():
    logger.info(f"Listando estudiantes")
    students = list(collection.find({}, {"_id": 0}))
    return students

# GET: obtener estudiante
@app.get("/estudiantes/{estudiante_id}", response_model=EstudianteResponse)
def obtener_estudiante(estudiante_id: str):
    logger.info(f"Recuperando información del estudiante {estudiante_id}")
    stud_data = collection.find_one({"id": estudiante_id}, {"_id": 0} )
    if not stud_data:
        logger.warning(f"No se ha podido recuperar información del estudiante {estudiante_id}")
        raise HTTPException( status_code=404, detail="Student not found")
    return stud_data

# POST: crear estudiante
@app.post("/estudiantes",  response_model=EstudianteResponse, status_code=status.HTTP_201_CREATED)
def crear_estudiante(estudiante: EstudianteCreate):
    logger.info("Creando estudiante nuevo")
    stud_id = str(uuid.uuid4())
    new_student = EstudianteResponse(
        id=stud_id,
        nombre=estudiante.nombre,
        email=estudiante.email,
        edad=estudiante.edad
    )
    collection.insert_one(new_student.model_dump())
    logger.info("Estudiante nuevo creado correctamente")
    return new_student

# DELETE: eliminar estudiante
@app.delete("/estudiantes/{estudiante_id}",status_code=status.HTTP_204_NO_CONTENT)
def eliminar_estudiante(estudiante_id: str):
    logger.info(f"Eliminando estudiante {estudiante_id}")
    result = collection.delete_one({"id": estudiante_id})
    logger.info(f"Estudiante {estudiante_id} eliminado correctamente")
    if result.deleted_count == 0:
        logger.warning(f"No se ha encontrado al estudiante {estudiante_id}")
        raise HTTPException( status_code=404, detail="Student not found")

# PUT: actualizar estudiante
@app.put("/estudiantes/{estudiante_id}", response_model=EstudianteResponse)
def actualizar_estudiante(estudiante_id: str, estudiante: EstudianteCreate):
    logger.info(f"Actualizando estudiante {estudiante_id}")
    stud_data = collection.find_one_and_update(
        {"id": estudiante_id},
        {"$set": estudiante.model_dump()},
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER,
    )
    if not stud_data:
        logger.warning(f"No se ha encontrado al estudiante {estudiante_id}")
        raise HTTPException(status_code=404, detail="Student not found")
    logger.info(f"Estudiante {estudiante_id} actualizado correctamente")
    return stud_data


@app.get("/")
def root():
    logger.info("Página principal")
    return {"message": "CRUD API"}
