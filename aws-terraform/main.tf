terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_ecs_cluster" "this" {
  name = var.cluster_name
}

resource "aws_iam_role" "ecs_task_execution" {
  name = "ecsTaskExecutionRole-${var.cluster_name}"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "ecs-tasks.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "ecs_task_execution_attach" {
  role       = aws_iam_role.ecs_task_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_lb" "alb" {
  name               = "${var.cluster_name}-alb"
  internal           = false
  load_balancer_type = "application"
  subnets            = var.public_subnets
  security_groups    = var.alb_security_groups
}

resource "aws_lb_target_group" "tg" {
  name     = "${var.cluster_name}-tg"
  port     = 8000
  protocol = "HTTP"
  vpc_id   = var.vpc_id
  health_check {
    path                = "/health"
    interval            = 30
    healthy_threshold   = 2
    unhealthy_threshold = 2
  }
}

resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.alb.arn
  port              = "80"
  protocol          = "HTTP"
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.tg.arn
  }
}

data "template_file" "container_def" {
  template = file("./container_definitions.json.tpl")
  vars = {
    ecr_image = var.ecr_image
    container_name = var.container_name
  }
}

resource "aws_ecs_task_definition" "task" {
  family                   = var.task_family
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.task_cpu
  memory                   = var.task_memory
  execution_role_arn       = aws_iam_role.ecs_task_execution.arn
  container_definitions    = data.template_file.container_def.rendered
}

resource "aws_ecs_service" "service" {
  name            = var.service_name
  cluster         = aws_ecs_cluster.this.id
  task_definition = aws_ecs_task_definition.task.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = var.private_subnets
    security_groups = var.service_security_groups
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.tg.arn
    container_name   = var.container_name
    container_port   = 8000
  }

  depends_on = [aws_lb_listener.http]
}

resource "aws_db_subnet_group" "rds_subnets" {
  name       = "${var.cluster_name}-rds-subnets"
  subnet_ids = var.db_subnets
}

resource "aws_db_instance" "postgres" {
  identifier         = "${var.cluster_name}-db"
  allocated_storage  = var.db_allocated_storage
  engine             = "postgres"
  engine_version     = var.db_engine_version
  instance_class     = var.db_instance_class
  name               = var.db_name
  username           = var.db_username
  password           = var.db_password
  db_subnet_group_name = aws_db_subnet_group.rds_subnets.name
  skip_final_snapshot = true
  publicly_accessible = false
}

resource "aws_elasticache_subnet_group" "redis_subnet_group" {
  name       = var.redis_subnet_group
  subnet_ids = var.cache_subnets
}

resource "aws_elasticache_replication_group" "redis" {
  replication_group_id          = "${var.cluster_name}-redis"
  replication_group_description = "Redis for ${var.cluster_name}"
  engine                        = "redis"
  node_type                     = var.redis_node_type
  number_cache_clusters         = var.redis_num_nodes
  parameter_group_name          = var.redis_parameter_group
  port                          = var.redis_port
  subnet_group_name             = aws_elasticache_subnet_group.redis_subnet_group.name
}

output "alb_dns" {
  value = aws_lb.alb.dns_name
}

output "ecs_cluster_id" {
  value = aws_ecs_cluster.this.id
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.address
}

output "redis_replication_group_id" {
  value = aws_elasticache_replication_group.redis.id
}
