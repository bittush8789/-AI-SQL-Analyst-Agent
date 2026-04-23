# 🚀 AI SQL Analyst Agent - Production Deployment

An enterprise-grade AI-powered business intelligence platform that converts natural language queries into SQL insights, visualizations, and trend analysis.

[![CI Pipeline](https://github.com/bittush8789/-AI-SQL-Analyst-Agent/actions/workflows/ci.yml/badge.svg)](https://github.com/bittush8789/-AI-SQL-Analyst-Agent/actions/workflows/ci.yml)
[![Deployment KIND](https://github.com/bittush8789/-AI-SQL-Analyst-Agent/actions/workflows/deploy-kind.yml/badge.svg)](https://github.com/bittush8789/-AI-SQL-Analyst-Agent/actions/workflows/deploy-kind.yml)

---

## 🏗 Architecture Overview

The system is built with a microservices-ready architecture, leveraging modern DevOps and LLMOps practices.

- **Frontend**: Glassmorphic UI (HTML/CSS/JS)
- **Backend**: Python Flask (Gunicorn)
- **Database**: PostgreSQL (RDS) for Production, SQLite for Local
- **Cache & Sessions**: Redis (ElastiCache)
- **LLM**: Groq API (Llama-3.3-70B)
- **Orchestration**: Kubernetes (AWS EKS & local KIND)
- **CI/CD**: GitHub Actions

---

## 🚀 Getting Started

### 1. Local Development (Docker Compose)
The easiest way to run the full stack locally:

```bash
docker-compose up --build
```
Access the app at `http://localhost:5000`.

### 2. Local Kubernetes Testing (KIND)
Test the production-grade manifests locally in a KIND cluster:

```bash
# Create cluster with Ingress support
kind create cluster --config k8s/kind/kind-config.yaml

# Apply manifests
kubectl apply -f k8s/base/configs.yaml
kubectl apply -f k8s/base/deployment.yaml
```

---

## ☁️ Production Infrastructure (AWS)

The production environment is orchestrated via **Terraform** and deployed on **AWS EKS**.

### Components:
- **EKS Cluster**: Managed Kubernetes control plane.
- **RDS PostgreSQL**: Multi-AZ relational database.
- **ElastiCache Redis**: High-performance caching and session management.
- **ALB Ingress**: AWS Load Balancer Controller for external traffic.
- **ACM SSL**: Managed SSL certificates for secure HTTPS.

---

## 🤖 LLMOps Implementation

Our production LLM layer ensures reliability and cost-efficiency:
- **Prompt Versioning**: Managed via template structures.
- **Retry Logic**: Exponential backoff for API resiliency.
- **Latency Tracking**: Real-time monitoring of LLM response times.
- **Token Metrics**: Usage tracking and cost estimation per request.
- **Model Fallback**: Automated fallback to secondary models if primary fails.

---

## 📊 Monitoring & Observability

- **Prometheus**: Scrapes application metrics from `/metrics`.
- **Grafana**: Visualizes request rates, error codes, and pod health.
- **CloudWatch**: Logs aggregation and EKS cluster health monitoring.

---

## 🛠 CI/CD Workflow

1. **Linting & Unit Testing**: Ensures code quality on every push.
2. **Docker Build**: Creates optimized multi-stage images.
3. **Registry Push**: Images are pushed to **Amazon ECR**.
4. **Staging (KIND)**: Automated deployment to KIND cluster for smoke testing.
5. **Production (EKS)**: Blue/Green or Rolling update to the EKS cluster.

---

## 🔒 Security Standards

- **Non-root user**: Application runs as a restricted user inside containers.
- **Secrets Management**: Sensitive data stored in Kubernetes Secrets / AWS Secrets Manager.
- **Network Policies**: Restricted pod-to-pod communication.

---

## 📝 License
Distributed under the MIT License. See `LICENSE` for more information.

**Author**: Bittu Sharma  
**Repository**: [AI SQL Analyst Agent](https://github.com/bittush8789/-AI-SQL-Analyst-Agent)
