output "alb_dns" {
  value = aws_lb.alb.dns_name
}

output "ecs_cluster_id" {
  value = aws_ecs_cluster.this.id
}

output "ecs_service_name" {
  value = aws_ecs_service.service.name
}

output "rds_endpoint" {
  value = aws_db_instance.postgres.address
}

output "redis_replication_group_id" {
  value = aws_elasticache_replication_group.redis.id
}
