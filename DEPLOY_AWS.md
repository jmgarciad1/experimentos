# Despliegue en AWS (ECR → ECS Fargate con ALB)

Este documento es una guía práctica y concisa para publicar la imagen en ECR, registrar la task definition y ejecutar un servicio en ECS Fargate detrás de un Application Load Balancer (ALB). Adapte nombres, ARNs y VPC/subnets a su cuenta.

**Prerequisitos**
- Tener `aws` CLI autenticada y permisos para ECR, ECS, IAM, ELB, EC2 (networking) y Application Auto Scaling.
- `docker` instalado localmente para build/push.
- VPC, subnets privadas y públicas, y al menos una subnet pública para el ALB (o use la consola para crearlas).

## 1. Variables (ajustar)

```bash
AWS_REGION=us-east-1
ECR_REPO_NAME=prototipo-catalog
IMAGE_TAG=latest
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
CLUSTER_NAME=prototipo-cluster
SERVICE_NAME=prototipo-service
TASK_FAMILY=prototipo-task
CONTAINER_NAME=prototipo-container
SUBNETS="subnet-aaa,subnet-bbb"   # Use IDs reales separados por comas
SECURITY_GROUP=sg-0123456789abcdef0
```

## 2. Crear repositorio ECR (si no existe)

```bash
aws ecr create-repository --repository-name $ECR_REPO_NAME --region $AWS_REGION || true
ECR_URI=$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_NAME
```

## 3. Build, tag y push de la imagen

```bash
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
docker build -t $ECR_REPO_NAME -f services/catalog/Dockerfile services/catalog
docker tag $ECR_REPO_NAME:latest $ECR_URI:$IMAGE_TAG
docker push $ECR_URI:$IMAGE_TAG
```

## 4. Crear cluster ECS (Fargate)

```bash
aws ecs create-cluster --cluster-name $CLUSTER_NAME --region $AWS_REGION || true
```

## 5. IAM: role de ejecución de task (task execution role)

Si no existe, cree un role con la política administrada `AmazonECSTaskExecutionRolePolicy` y permita `ecs-tasks.amazonaws.com` como principal.

```bash
aws iam create-role --role-name ecsTaskExecutionRole --assume-role-policy-document file://infrastructure/ecs-execution-trust.json || true
aws iam attach-role-policy --role-name ecsTaskExecutionRole --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
```

Donde `infrastructure/ecs-execution-trust.json` contiene el trust policy estándar para ECS tasks.

## 6. Task definition (plantilla mínima)

Edite `infrastructure/task-definition.json` y reemplace la imagen por `$ECR_URI:$IMAGE_TAG`. Ejemplo mínimo (Fargate):

```json
{
  "family": "prototipo-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::${AWS_ACCOUNT_ID}:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "prototipo-container",
      "image": "REPLACE_WITH_ECR_URI",
      "portMappings": [{"containerPort": 8000, "protocol": "tcp"}],
      "essential": true,
      "environment": [{"name": "ENV", "value": "prod"}]
    }
  ]
}
```

Registrar la definición:

```bash
sed -e "s|REPLACE_WITH_ECR_URI|$ECR_URI:$IMAGE_TAG|g" infrastructure/task-definition.json | aws ecs register-task-definition --cli-input-json file://-
```

## 7. Crear ALB, target group y listener (CLI rápido)

Crear un target group (HTTP):

```bash
aws elbv2 create-target-group --name prototipo-tg --protocol HTTP --port 8000 --vpc-id vpc-xxxx --target-type ip --health-check-path /health
```

Crear ALB y listener (simplificado):

```bash
aws elbv2 create-load-balancer --name prototipo-alb --subnets subnet-aaa subnet-bbb --security-groups $SECURITY_GROUP
ARN_ALB=$(aws elbv2 describe-load-balancers --names prototipo-alb --query 'LoadBalancers[0].LoadBalancerArn' --output text)
aws elbv2 create-listener --load-balancer-arn $ARN_ALB --protocol HTTP --port 80 --default-actions Type=forward,TargetGroupArn=$(aws elbv2 describe-target-groups --names prototipo-tg --query 'TargetGroups[0].TargetGroupArn' --output text)
```

Nota: ajustar `vpc-id`, `subnets` y `security-groups` según su red.

## 8. Crear el servicio ECS (Fargate) apuntando al ALB

```bash
aws ecs create-service \
  --cluster $CLUSTER_NAME \
  --service-name $SERVICE_NAME \
  --task-definition $TASK_FAMILY \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[${SUBNETS//,/ ]},securityGroups=[$SECURITY_GROUP],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=$(aws elbv2 describe-target-groups --names prototipo-tg --query 'TargetGroups[0].TargetGroupArn' --output text),containerName=$CONTAINER_NAME,containerPort=8000"
```

Si prefiere, cree el servicio desde la consola ECS para facilitar la configuración de load balancer y VPC.

## 9. Autoscaling (básico)

Registrar target escalable y política de scaling (ejemplo por CPU):

```bash
aws application-autoscaling register-scalable-target --service-namespace ecs --resource-id service/$CLUSTER_NAME/$SERVICE_NAME --scalable-dimension ecs:service:DesiredCount --min-capacity 1 --max-capacity 10

aws application-autoscaling put-scaling-policy --service-namespace ecs --resource-id service/$CLUSTER_NAME/$SERVICE_NAME --scalable-dimension ecs:service:DesiredCount --policy-name cpu-target-tracking --policy-type TargetTrackingScaling --target-tracking-scaling-policy-configuration file://infrastructure/cpu-tracking.json
```

Donde `cpu-tracking.json` define la métrica target (ej. targetValue 60).

## 10. Verificación y pruebas

- Verificar tasks y contenedores:

```bash
aws ecs list-tasks --cluster $CLUSTER_NAME
aws ecs describe-tasks --cluster $CLUSTER_NAME --tasks <task-arn>
```

- Probar URL del ALB (o DNS) en `/health` y en el endpoint `/api/catalog/search`.

## 11. Observabilidad y recomendaciones (resumen)

- Exponer métricas de la app (`/metrics`) y recogerlas con Prometheus + Grafana.
- Configurar alertas en CloudWatch/Prometheus para: p95 latency, error rate, y saturación de CPU/DB connections.
- Usar ElastiCache Redis (cache-aside) para reducir latencia en búsquedas frecuentes.
- Mantener pool de DB configurado y aplicar retries/backoff para errores transitorios.
- Para pruebas reproducibles, ejecute Locust contra el ALB (sin tráfico intencionalmente malformado) y guarde CSVs.

---

Si quiere, puedo:
- Generar un `task-definition.json` completo desde la configuración actual del proyecto.
- Ejecutar una corrida de Locust sin escenario malformado y adjuntar resultados.
