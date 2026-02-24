from locust import HttpUser, task, between
import random
from datetime import date

class CatalogUser(HttpUser):
    wait_time = between(1, 2)

    @task(90)
    def search_found(self):
        payload = {
            "codigo_ciudad": "SCL",
            "fecha_desde": date.today().isoformat(),
            "fecha_hasta": date.today().isoformat(),
            "nombre": "Hotel"
        }
        self.client.post("/api/catalog/search", json=payload)

    @task(9)
    def search_not_found(self):
        payload = {
            "codigo_ciudad": "SCL",
            "fecha_desde": date.today().isoformat(),
            "fecha_hasta": date.today().isoformat(),
            "nombre": "NoExiste_" + str(random.randint(1,10000))
        }
        self.client.post("/api/catalog/search", json=payload)

    # reducir peso a ~1%: 90 + 9 + 1 => malformed representa ~1% de las solicitudes
    @task(1)
    def search_malformed(self):
        payload = {
            "codigo_ciudad": "SCL",
            "fecha_desde": date.today().isoformat(),
            "fecha_hasta": date.today().isoformat(),
            "unknown": "x"
        }
        self.client.post("/api/catalog/search", json=payload)
