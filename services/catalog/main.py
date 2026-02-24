from fastapi import FastAPI, Depends, HTTPException, Request
from typing import List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from prometheus_client import Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

try:
    from services.catalog.models import Propiedad, SearchCriteria
    from services.catalog.db import get_db, init_db
    from services.catalog.db_models import PropiedadORM, HabitacionORM, DisponibilidadORM
    from services.catalog.cache import get as cache_get, set as cache_set, make_key
except ModuleNotFoundError:
    from models import Propiedad, SearchCriteria
    from db import get_db, init_db
    from db_models import PropiedadORM, HabitacionORM, DisponibilidadORM
    # fallback cache imports when code is flattened into /app
    try:
        from cache import get as cache_get, set as cache_set, make_key
    except Exception:
        # ensure names exist to avoid NameError during requests
        cache_get = None
        cache_set = None
        def make_key(_):
            return None

app = FastAPI(title="Catalog Search - Prototipo", version="0.2")

# Prometheus metric
REQUEST_LATENCY = Histogram('catalog_search_latency_seconds', 'Latency for catalog search', ['outcome'])

@app.get('/metrics')
def metrics():
    return generate_latest()

def _orm_to_pydantic(p: PropiedadORM) -> Propiedad:
    habitaciones = []
    for h in p.habitaciones:
        disponibilidad = [
            {"fecha": d.fecha, "cantidadDisp": d.cantidadDisp} for d in h.disponibilidad
        ]
        habitaciones.append(
            {
                "id": h.id,
                "tipo": h.tipo,
                "amenidades": (h.amenidades or "").split(",") if h.amenidades else [],
                "capacidad": h.capacidad,
                "disponibilidad": disponibilidad,
            }
        )
    return Propiedad(
        id=p.id,
        nombre=p.nombre,
        tipo=p.tipo,
        direccion=p.direccion,
        codigo_ciudad=p.codigo_ciudad,
        descripcion=p.descripcion,
        estrellas=p.estrellas,
        amenidades=(p.amenidades or "").split(",") if p.amenidades else [],
        imagenes=(p.imagenes or "").split(",") if p.imagenes else [],
        politicas=p.politicas,
        habitaciones=habitaciones,
    )


@app.on_event("startup")
async def startup():
    try:
        await init_db()
    except Exception:
        pass


@app.post("/api/catalog/search", response_model=List[Propiedad])
async def search_catalog(criteria: SearchCriteria, db: AsyncSession = Depends(get_db)):
    start = time.time()
    stmt = (
        select(PropiedadORM)
        .options(
            selectinload(PropiedadORM.habitaciones).selectinload(HabitacionORM.disponibilidad)
        )
        .join(PropiedadORM.habitaciones)
        .join(HabitacionORM.disponibilidad)
        .where(
            PropiedadORM.codigo_ciudad == criteria.codigo_ciudad,
            DisponibilidadORM.fecha >= criteria.fecha_desde,
            DisponibilidadORM.fecha <= criteria.fecha_hasta,
            HabitacionORM.capacidad >= (criteria.capacidad or 1),
            DisponibilidadORM.cantidadDisp > 0,
        )
        .distinct()
    )

    if getattr(criteria, "nombre", None):
        stmt = stmt.where(PropiedadORM.nombre.ilike(f"%{criteria.nombre}%"))

    # Try cache first (cache key depends on criteria)
    try:
        crit_dict = criteria.model_dump()
    except Exception:
        crit_dict = {k: getattr(criteria, k) for k in ['codigo_ciudad','fecha_desde','fecha_hasta','capacidad','nombre'] if hasattr(criteria,k)}

    key = make_key(crit_dict)
    cached = None
    try:
        cached = await cache_get(key)
    except Exception:
        cached = None

    if cached is not None:
        REQUEST_LATENCY.labels(outcome='cache_hit').observe(time.time() - start)
        return cached

    scalar_res = await db.scalars(stmt)
    props = scalar_res.all()
    results = [_orm_to_pydantic(p) for p in props]

    # set cache asynchronously (best-effort)
    try:
        await cache_set(key, [r.model_dump() if hasattr(r,'model_dump') else r for r in results])
    except Exception:
        pass

    REQUEST_LATENCY.labels(outcome='cache_miss').observe(time.time() - start)
    return results
