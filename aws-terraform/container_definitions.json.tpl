[
  {
    "name": "${container_name}",
    "image": "${ecr_image}",
    "portMappings": [
      {"containerPort": 8000, "protocol": "tcp"}
    ],
    "essential": true,
    "environment": [
      {"name": "ENV", "value": "production"}
    ]
  }
]
