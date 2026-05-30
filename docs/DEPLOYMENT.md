# Deployment Guide

## Local Docker

1. Copy `.env.example` to `.env`
2. Set `GROQ_API_KEY`
3. Run `docker compose up --build`

## AWS EC2

1. Provision an Ubuntu instance
2. Install Docker and Docker Compose plugin
3. Clone the repository
4. Add `.env`
5. Run `docker compose up -d --build`
6. Put Nginx or ALB in front of port `8000`

## AWS ECS

1. Build and push the image to ECR
2. Create an ECS task definition with:
   - CPU and memory sized for embedding model usage
   - environment variables from AWS Secrets Manager
   - port `8000`
3. Attach an Application Load Balancer
4. Use CloudWatch for logs and health checks

## Elastic Beanstalk

1. Package the project with `Dockerfile` and `docker-compose.yml`
2. Create a multi-container or Docker platform environment
3. Add environment variables in the Beanstalk console
4. Configure health check path as `/health`

## Recommended Production Additions

- Move secrets into AWS Secrets Manager or SSM Parameter Store
- Attach WAF or API Gateway if public facing
- Persist `data/` on EBS, EFS, or switch fully to Pinecone-backed vectors
- Forward logs to CloudWatch, Datadog, or OpenSearch
