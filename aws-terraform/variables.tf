variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "vpc_id" {
  type = string
}

variable "public_subnets" {
  type = list(string)
}

variable "private_subnets" {
  type = list(string)
}

variable "db_subnets" {
  type = list(string)
}

variable "cache_subnets" {
  type = list(string)
}

variable "alb_security_groups" {
  type = list(string)
}

variable "service_security_groups" {
  type = list(string)
}

variable "cluster_name" {
  type    = string
  default = "prototipo-cluster"
}

variable "service_name" {
  type    = string
  default = "prototipo-service"
}

variable "task_family" {
  type    = string
  default = "prototipo-task"
}

variable "container_name" {
  type    = string
  default = "prototipo-container"
}

variable "ecr_image" {
  type = string
}

variable "task_cpu" {
  type    = string
  default = "512"
}

variable "task_memory" {
  type    = string
  default = "1024"
}

variable "task_cpu_int" {
  type    = number
  default = 512
}

variable "desired_count" {
  type    = number
  default = 2
}

variable "db_allocated_storage" {
  type    = number
  default = 20
}

variable "db_engine_version" {
  type    = string
  default = "15"
}

variable "db_instance_class" {
  type    = string
  default = "db.t3.micro"
}

variable "db_name" {
  type    = string
  default = "prototipo"
}

variable "db_username" {
  type    = string
  default = "prototipo"
}

variable "db_password" {
  type = string
}

variable "redis_node_type" {
  type    = string
  default = "cache.t3.small"
}

variable "redis_num_nodes" {
  type    = number
  default = 1
}

variable "redis_parameter_group" {
  type    = string
  default = "default.redis6.x"
}

variable "redis_port" {
  type    = number
  default = 6379
}

variable "redis_subnet_group" {
  type    = string
  default = "prototipo-redis-subnet-group"
}
