# Enterprise Containerized CI/CD Platform on AWS

## Project Overview

A production-style containerized IT support ticket
management platform deployed on AWS with automated
CI/CD, scalable infrastructure, secure networking,
and deployment failure recovery.

## Architecture

![AWS Architecture](architecture/architecture.png)

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, NGINX |
| Backend | Python, FastAPI |
| Database | Amazon DynamoDB |
| Containerization | Docker |
| Container Registry | Amazon ECR |
| Container Orchestration | Amazon ECS Fargate |
| Continuous Integration | AWS CodeBuild |
| Continuous Delivery | AWS CodePipeline |
| Source Control | GitHub |
| Source Integration | AWS CodeConnections |
| Load Balancing | Application Load Balancer |
| DNS | Cloudflare |
| TLS Certificate | AWS Certificate Manager |
| Monitoring | Amazon CloudWatch |
| Access Management | AWS IAM |

## Key Features

- Automated GitHub-triggered CI/CD pipeline
- Automated application testing with pytest
- Versioned frontend and backend container images
- Multi-AZ ECS Fargate deployment
- Private subnet application hosting
- Application Load Balancer health checks
- ECS Service Auto Scaling
- ECS deployment circuit breaker and rollback
- Amazon ECR vulnerability scanning
- ECR image lifecycle management
- HTTPS with ACM-managed TLS certificates
- HTTP-to-HTTPS redirection
- IAM resource-scoped permissions

## CI/CD Workflow

1. Developer pushes code to the GitHub main branch.
2. AWS CodeConnections detects the source change.
3. AWS CodePipeline starts an execution.
4. AWS CodeBuild builds the backend Docker image.
5. Automated pytest tests validate the application.
6. CodeBuild builds the frontend Docker image.
7. Both images are pushed to Amazon ECR.
8. An imagedefinitions.json artifact is generated.
9. CodePipeline deploys a new ECS task definition.
10. ECS performs a rolling deployment.

## Application Traffic Flow

User Browser
    → DNS Resolution via Cloudflare
    → Application Load Balancer
    → NGINX Frontend Container
    → FastAPI Backend Container
    → Amazon DynamoDB

## Security Implementation

- ECS tasks deployed in private subnets.
- Security group-based network access control.
- IAM task roles for DynamoDB access.
- IAM execution roles for container startup.
- Resource-scoped CI/CD service role permissions.
- HTTPS encryption between clients and the ALB.
- ECR image vulnerability scanning.

## Reliability and Scalability

- ECS tasks distributed across two Availability Zones.
- Application Load Balancer target health checks.
- CPU-based ECS Service Auto Scaling.
- Rolling container deployments.
- Deployment circuit breaker with rollback enabled.
- Persistent application data stored in DynamoDB.

## Troubleshooting Experience

- Resolved IAM StartBuild and PassRole errors.
- Fixed missing container image tag errors.
- Corrected CI/CD artifact configuration.
- Resolved case-sensitive ECS container name mismatch.
- Fixed GitHub App-based automatic pipeline triggers.
- Troubleshot ALB connectivity and security groups.
- Resolved Cloudflare origin connectivity errors.
- Configured deployment failure and rollback testing.

## Infrastructure Region

Asia Pacific (Singapore) — ap-southeast-1

## Application URL

https://support.evindu.site

The application was deployed for demonstration purposes.
Availability depends on the AWS lab resources being active.

## Project Limitations

This is a production-style learning project.
Application authentication and end-to-end TLS encryption
between the ALB and ECS tasks are not implemented.

## Author

Evindu Senanayake

Cloud Engineering | DevOps | Infrastructure Operations