# Docker and CI/CD

**Subject 11 of 17** · [All subjects](../README.md)

Packages the applications and tests every change automatically.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Docker](#topic-1-docker) | 1 to 3 | [5 exercises](topic_01_docker/exercises/tasks.md) |
| [2. CI/CD and Kubernetes](#topic-2-cicd-and-kubernetes) | 4 to 6 | [5 exercises](topic_02_cicd_and_kubernetes/exercises/tasks.md) |

## Topic 1: Docker

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Containers and images](topic_01_docker/01_docker_basics.md) | What a container is, run, ports, volumes, layers, tags, registries | core |
| [2. A good Dockerfile for an AI application](topic_01_docker/02_dockerfile_for_ai_apps.md) | Layer cache, small images, non-root user, secrets, health check | core |
| [3. Docker Compose](topic_01_docker/03_docker_compose.md) | Application, PostgreSQL and Redis together, networks, health checks | core |

**Exercises:** [tasks for Docker](topic_01_docker/exercises/tasks.md)

## Topic 2: CI/CD and Kubernetes

| Sub-topic | What's inside | First round |
|---|---|---|
| [4. CI with GitHub Actions](topic_02_cicd_and_kubernetes/04_github_actions.md) | Workflows, lint, types, tests, secrets, caching, evals | core |
| [5. Deployment and releases](topic_02_cicd_and_kubernetes/05_deployment_strategies.md) | Pipelines, versions, rolling, blue/green, canary, feature flags, rollback | later |
| [6. Kubernetes concepts](topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md) | Pods, deployments, services, scaling, GPUs, when you need it | later |

**Exercises:** [tasks for CI/CD and Kubernetes](topic_02_cicd_and_kubernetes/exercises/tasks.md)
