# Informe de comparación: `prototipo` vs `MISO-Final-Project`

Fecha: 2026-02-24

Resumen: este informe mapea la estructura del proyecto `prototipo` con la del repositorio de referencia `MISO-Final-Project` y lista diferencias relevantes, brechas y recomendaciones para igualar la organización cuando sea necesario.

1) Listado de carpetas y archivos clave (resumen)

- `prototipo/` contiene:
  - `.dockerignore`, `DEPLOY_AWS.md`, `docker-compose.yml`, `pytest.ini`, `README.md`
  - Directorios: `infrastructure/`, `services/`, `tests/`
  - `prototipo/infrastructure/` contiene: `task-definition.json`
  - `prototipo/services/` contiene: `catalog/` (servicio principal)
  - `prototipo/services/catalog/` contiene: `Dockerfile`, `main.py`, `models.py`, `requirements.txt`, `__init__.py`

- `MISO-Final-Project/` contiene (resumen):
  - Top-level: `.git`, `BLUE_GREEN_SERVICE_DISCOVERY_RESEARCH.md`, `infrastructure/`, `scripts/`, `services/`, `readme.md`
  - `MISO-Final-Project/infrastructure/` contiene Terraform: `main.tf`, `modules/`, `outputs.tf`, `providers.tf`, `variables.tf`, `terraform.tfvars.example`
  - `MISO-Final-Project/services/` contiene múltiples servicios: `grafana/`, `init-db/`, `init-scripts/`, `inventory-service/`, `orders-service/`, `prometheus/` (cada uno con Dockerfile, código, configs)

2) Comparación detallada (mapa y brechas)

- Agrupación por servicios:
  - MISO: `services/` agrupa múltiples microservicios (cada uno en su propia carpeta con Dockerfile, código, tests y configs).
  - Prototipo: `services/` contiene solo `catalog/` (prototipo de un solo servicio). Esto cumple la estructura general (carpeta `services` con subcarpetas por servicio). No es una brecha, sino una simplificación esperable en un prototipo.

- Infraestructura:
  - MISO: Infraestructura expresada por Terraform completa en `infrastructure/` con módulos (VPC, ECS, RDS, etc.).
  - Prototipo: `infrastructure/task-definition.json` (plantilla ECS task). Falta IaC equivalente (Terraform) y módulos reutilizables. Brecha: falta la automatización completa para crear RDS/ElastiCache/ECS.

- Scripts y utilidades:
  - MISO incluye `scripts/`, `init-db/` y `init-scripts/` para bootstrap de DB y datos de prueba.
  - Prototipo no incluye scripts de inicialización ni datos de ejemplo. Recomendado: agregar `services/catalog/init-db` y `scripts/` con SQL de ejemplo para pruebas de carga.

- Documentación y ejemplos de despliegue:
  - MISO: README por servicio, `BLUE_GREEN_SERVICE_DISCOVERY_RESEARCH.md` y múltiples docs.
  - Prototipo: `README.md` y `DEPLOY_AWS.md` están presentes; podrían enriquecerse con ejemplos de configuración (RDS, Redis) y comandos Terraform/CloudFormation.

- Tests y CI:
  - MISO: cada servicio incluye pruebas y `buildspec.yml` (CI) en varios servicios.
  - Prototipo: tests básicos en `tests/test_api.py` (unitario). Recomendado: añadir `buildspec.yml` o workflows CI (GitHub Actions) si se desea parity.

3) Recomendaciones accionables para igualar la estructura (priorizadas)

1. Mantener `services/` con subcarpetas por servicio — ya está correcto. Añadir carpetas de ejemplo para otros servicios si desea paridad visual (`inventory-service/`, `orders-service`) con placeholders.
2. Añadir `infrastructure/terraform/` con `main.tf` y módulos básicos (vpc, ecs, rds, redis) copiando la estructura de `MISO-Final-Project/infrastructure/` para automatizar despliegue.
3. Añadir `scripts/` con `init-db` SQL y scripts de carga (se utilizan en MISO-Final-Project) para pruebas de integración y Locust.
4. Añadir `buildspec.yml` y/o GitHub Actions workflows por servicio para CI/CD y paridad con MISO.
5. Enriquecer `prototipo/DEPLOY_AWS.md` con ejemplos concretos de parámetros (RDS endpoint placeholders, Redis endpoint, security groups) y la plantilla Terraform mínima.

4) Checklist (tareas recomendadas)

- [ ] Crear `prototipo/services/inventory-service/` y `prototipo/services/orders-service/` (placeholders con Dockerfile, README)
- [ ] Añadir `prototipo/scripts/init-db/` con SQL de ejemplo y `prototipo/scripts/load_test.sh`
- [ ] Añadir `prototipo/infrastructure/main.tf` y `prototipo/infrastructure/modules/` (vpc, ecs, rds, redis)
- [ ] Añadir CI: `ci/buildspec.yml` o `.github/workflows/ci.yml`
- [ ] Documentar variables y pasos en `DEPLOY_AWS.md`

5) Conclusión

La estructura del `prototipo` cumple la convención principal observada en `MISO-Final-Project` (carpeta `services` que aloja servicios independientes). Las diferencias son intencionales y propias de un prototipo (menos servicios, infra mínima, ausencia de scripts y CI). Si el objetivo es obtener paridad total, aplicar las recomendaciones y la checklist anterior.

Si quieres, puedo:
- Generar automáticamente las carpetas placeholder para `inventory-service` y `orders-service`.
- Agregar un ejemplo mínimo de Terraform en `prototipo/infrastructure` (plantilla con recursos VPC/ECS/RDS/ElastiCache).
- Crear scripts de inicialización y un job de CI simple.

Indica la(s) acción(es) que prefieres y la implemento.

*** Fin del informe
