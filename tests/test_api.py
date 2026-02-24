from fastapi.testclient import TestClient
from services.catalog.main import app
from services.catalog.db import get_db
from datetime import date
from types import SimpleNamespace

client = TestClient(app)


def sample_property_obj():
    d = SimpleNamespace(fecha=date.today(), cantidadDisp=3)
    h = SimpleNamespace(id=10, tipo="doble", amenidades="tv", capacidad=2, disponibilidad=[d])
    p = SimpleNamespace(
        id=1,
        nombre="Hotel Test",
        tipo="hotel",
        direccion="Calle Falsa 123",
        codigo_ciudad="SCL",
        descripcion="Prueba",
        estrellas=4.5,
        amenidades="wifi,piscina",
        imagenes="img1.jpg",
        politicas="No fumar",
        habitaciones=[h],
    )
    return p


async def fake_get_db():
    class FakeSession:
        async def scalars(self, stmt):
            class All:
                def all(self):
                    return [sample_property_obj()]
            return All()

    yield FakeSession()


app.dependency_overrides[get_db] = fake_get_db


def test_search_returns_property_when_available():
    payload = {
        "codigo_ciudad": "SCL",
        "fecha_desde": date.today().isoformat(),
        "fecha_hasta": date.today().isoformat(),
        "capacidad": 1,
    }
    resp = client.post("/api/catalog/search", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["id"] == 1


def test_search_invalid_payload_returns_422():
    # missing required fields
    resp = client.post("/api/catalog/search", json={})
    assert resp.status_code == 422


def test_search_returns_empty_when_no_results():
    # override get_db to return empty result
    async def empty_get_db():
        class FakeSession:
            async def scalars(self, stmt):
                class All:
                    def all(self):
                        return []
                return All()
        yield FakeSession()

    from services.catalog.db import get_db as real_get_db
    app.dependency_overrides[real_get_db] = empty_get_db

    payload = {
        "codigo_ciudad": "SCL",
        "fecha_desde": date.today().isoformat(),
        "fecha_hasta": date.today().isoformat(),
    }
    resp = client.post("/api/catalog/search", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 0
    # limpiar override para no afectar otros tests
    del app.dependency_overrides[real_get_db]


def test_search_by_nombre_filters_results():
    # Basic test: enviar `nombre` retorna resultados
    from services.catalog.db import get_db as real_get_db
    # asegurar override explícito para esta prueba
    app.dependency_overrides[real_get_db] = fake_get_db
    payload_match = {
        "codigo_ciudad": "SCL",
        "fecha_desde": date.today().isoformat(),
        "fecha_hasta": date.today().isoformat(),
        "nombre": "Hotel",
    }
    resp = client.post("/api/catalog/search", json=payload_match)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    del app.dependency_overrides[real_get_db]
