from datetime import date
from db import AsyncSessionLocal, engine
from db_models import PropiedadORM, HabitacionORM, DisponibilidadORM, Base
from sqlalchemy import select, func


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        q = await session.execute(select(func.count()).select_from(PropiedadORM))
        count = q.scalar_one()
        if count > 0:
            return

        p = PropiedadORM(
            nombre="Hotel Test",
            tipo="hotel",
            direccion="Calle Falsa 123",
            codigo_ciudad="SCL",
            descripcion="Seed",
            estrellas=4.5,
            amenidades=",".join(["wifi", "piscina"]),
            imagenes=",".join(["img1.jpg"]),
            politicas="No fumar",
            habitaciones=[
                HabitacionORM(
                    tipo="doble",
                    amenidades=",".join(["tv"]),
                    capacidad=2,
                    disponibilidad=[
                        DisponibilidadORM(fecha=date.today(), cantidadDisp=3)
                    ],
                )
            ],
        )
        session.add(p)
        await session.commit()


if __name__ == "__main__":
    import asyncio

    asyncio.run(seed())
