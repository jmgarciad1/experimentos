from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class Disponibilidad(BaseModel):
    fecha: date
    cantidadDisp: int

class Habitacion(BaseModel):
    id: int
    tipo: str
    amenidades: List[str]
    capacidad: int
    disponibilidad: List[Disponibilidad]

class Propiedad(BaseModel):
    id: int
    nombre: str
    tipo: str
    direccion: str
    codigo_ciudad: str
    descripcion: str
    estrellas: float
    amenidades: List[str]
    imagenes: List[str]
    politicas: str
    habitaciones: List[Habitacion]


class SearchCriteria(BaseModel):
    codigo_ciudad: str
    fecha_desde: date
    fecha_hasta: date
    nombre: Optional[str] = None
    capacidad: Optional[int] = 1
    
    model_config = {
        "extra": "forbid"
    }
