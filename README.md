# Prototipo - Catalog Search (Experimento 1)

Proyecto mínimo reproducible del endpoint `POST /api/catalog/search` solicitado en el Experimento 1.


Run localmente:

1. Build y correr con Docker Compose

```bash
docker-compose up --build
```

2. La API quedará disponible en `http://localhost:8000`.

3. Dependencias de desarrollo y pruebas

Instalar dependencias de desarrollo (tests y herramientas de carga):

```bash
python -m venv .venv
source .venv/bin/activate   # PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r services/catalog/requirements-dev.txt
```

Ejecutar pruebas unitarias:

```bash
pip install -r services/catalog/requirements.txt
pytest -q
```

Estructura relevante:

- `service/` : código del servicio FastAPI
- `services/catalog/` : código del servicio FastAPI
- `docker-compose.yml` : arranque local
- `tests/` : pruebas unitarias
- `DEPLOY_AWS.md` : guía paso a paso para desplegar en AWS (ECR + ECS Fargate)
