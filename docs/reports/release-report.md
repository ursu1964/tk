# Live Release Checklist

Use this during the real cluster run. Check each item and attach evidence links.
For an auto-filled snapshot, use `scripts/render_release_report.py` with the GitHub Actions artifacts from verification and rollback.

## 0. Run Metadata

- Date:
- Reviewer:
- Environment:
- Namespace:
- Release version / image tag:
- Deploy workflow run:
- Verify workflow run:
- Rollback workflow run:

## 1. Deploy

- [ ] Target environment confirmed
- [ ] Namespace confirmed
- [ ] Image tag / version confirmed
- [ ] Secrets and configuration confirmed
- [ ] Ingress / routing confirmed
- [ ] Deployment completed in real cluster
- [ ] No configuration mismatch detected

Evidence:
- Deploy workflow run:
- Deployment job URL:
- Deployment logs:
- Deployment metadata:
- Config diff summary:
- Image / tag:
- Commit SHA:
- Rollout status:

## 2. Promotion Gate

- [ ] `GET /health/promotion-gate` executed against deployed backend
- [ ] Endpoint reads live cluster state
- [ ] Release gate returned `ALLOW`
- [ ] Gate response archived

Evidence:
- Gate response:
- Gate artifact:
- Gate URL:
- Gate commit SHA:
- Gate verdict reason:
- Gate checked live endpoints:

## 3. Health

- [ ] `GET /health/live` returned success
- [ ] `GET /health/ready` returned success
- [ ] `GET /health/observability` returned success

Evidence:
- Live endpoint output:
- Ready endpoint output:
- Observability endpoint output:
- Health check timestamps:
- Endpoint base URL:

## 4. Observability

- [ ] Prometheus is collecting live metrics
- [ ] Grafana is reachable and healthy
- [ ] Alerting pipeline is active and visible
- [ ] Dashboards reflect live state

Evidence:
- Prometheus URL:
- Grafana URL:
- Alertmanager URL:
- Metrics query result:
- Dashboard link:
- Alert rule / status:
- Verification timestamp:

## 5. Verdict Check

- [ ] Smoke artifact returned `ALLOW`
- [ ] Reports UI returned `ALLOW`
- [ ] UI and artifact verdicts match

Evidence:
- Smoke artifact:
- Smoke artifact JSON:
- Smoke artifact Markdown:
- Reports UI link:
- Consistency note:
- UI screenshot / link:

## 6. Rollback

- [ ] Rollback executed in the same environment
- [ ] Previous stable version restored
- [ ] No residual errors or inconsistencies

Evidence:
- Rollback command:
- Rollback logs:
- Post-rollback status:
- Rollback workflow run:
- Rollback artifact:
- Recovery timestamp:

## 7. Shadow Mode

- [ ] Shadow evidence window complete
- [ ] Decision accuracy recorded
- [ ] Override rate recorded
- [ ] Rollback rate recorded
- [ ] Canary rejection rate recorded

Evidence:
- Shadow summary:
- Thresholds:
- Window start:
- Window end:

## 8. Security

- [ ] Authentication validated
- [ ] RBAC validated
- [ ] Secrets handling validated
- [ ] Exposed endpoints reviewed
- [ ] Control permissions reviewed

Evidence:
- Security notes:
- Review timestamp:
- Reviewer:

## 9. Final Decision

- Decision:
- Justification:
- Reviewer:
- Time:

## 10. Archive

- Smoke artifact stored:
- Gate verdict stored:
- Rollback result stored:
- Shadow summary stored:
- Security notes stored:
- Release report stored:
