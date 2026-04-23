# Kubernetes Integration

This directory now contains the production hardening scaffold for the platform:

- isolated namespaces for core, runtime, agents, simulation, data, and observability
- PostgreSQL StatefulSet for the platform data layer
- API deployment for the frontend BFF, decision layer, control layer, and digital twin HTTP surface
- worker deployments for runtime, analytics, predictive, and MARL processing
- agent heartbeat deployment for the distributed agent network
- Prometheus and Grafana manifests for first-class observability
- RBAC for controlled Kubernetes scaling

The architecture stays rollback-enabled and shadow-first:

Observe → Analyze → Predict → Decide → Simulate → Validate → Act → Learn

Recommended deployment settings:

- `PROMETHEUS_URL`
- `KUBERNETES_ENABLED=true`
- `KUBERNETES_API_SERVER`
- `KUBERNETES_NAMESPACE`
- `KUBERNETES_DEFAULT_DEPLOYMENT`

Apply order:

1. namespaces
2. data layer
3. platform API
4. runtime workers
5. agent system
6. observability
7. RBAC
