from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, Table

Base = declarative_base()


class PropiedadORM(Base):
    __tablename__ = "propiedades"
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    tipo = Column(String)
    direccion = Column(String)
    codigo_ciudad = Column(String, index=True)
    descripcion = Column(String)
    estrellas = Column(Float)
    amenidades = Column(String)  # comma-separated
    imagenes = Column(String)    # comma-separated
    politicas = Column(String)

    habitaciones = relationship("HabitacionORM", back_populates="propiedad", cascade="all, delete-orphan")


class HabitacionORM(Base):
    __tablename__ = "habitaciones"
    id = Column(Integer, primary_key=True)
    tipo = Column(String)
    amenidades = Column(String)
    capacidad = Column(Integer)
    propiedad_id = Column(Integer, ForeignKey("propiedades.id", ondelete="CASCADE"))

    propiedad = relationship("PropiedadORM", back_populates="habitaciones")
    disponibilidad = relationship("DisponibilidadORM", back_populates="habitacion", cascade="all, delete-orphan")


class DisponibilidadORM(Base):
    __tablename__ = "disponibilidades"
    id = Column(Integer, primary_key=True)
    fecha = Column(Date)
    cantidadDisp = Column(Integer)
    habitacion_id = Column(Integer, ForeignKey("habitaciones.id", ondelete="CASCADE"))

    habitacion = relationship("HabitacionORM", back_populates="disponibilidad")
