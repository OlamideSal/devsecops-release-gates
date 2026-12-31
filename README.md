# DevSecOps release gates

An AI-assisted personal lab showing how to combine automated tests, deployment policy checks, infrastructure configuration scanning and image vulnerability scanning in a release pipeline. No production systems or employer data are used.

## Workflow

```mermaid
flowchart LR
  A[Pull request] --> B[Unit tests]
  B --> C[Deployment policy]
  C --> D[Checkov configuration scan]
  D --> E[Build container]
  E --> F[Trivy image scan]
  F --> G[Review and approve]
```

Run the deterministic local checks:

```bash
python -m unittest discover -v
python gate.py deployment.json
```

With Docker, Trivy and Checkov installed in an isolated environment, extend the gate:

```bash
checkov --file deployment.json --framework kubernetes
docker build -t release-gate-demo:local .
trivy image --severity HIGH,CRITICAL --exit-code 1 release-gate-demo:local
```

Use reviewed, pinned scanner versions in actual CI. Scanners need network access to retrieve their rules and vulnerability database. Treat a nonzero exit as a blocked release; review findings, distinguish false positives from exploitable risk, and document any time-bounded exception with an owner. Do not bypass a failing gate silently.

The example Kubernetes image is intentionally a non-deployable placeholder. The local gate does not validate image provenance, credentials, all Kubernetes resource kinds or all Pod Security Standards; it evaluates a narrow set of controls. The Docker base image uses a tag for illustration, so pin its verified digest before production use. The root-read-only and non-root checks do not guarantee application compatibility.

## Operational considerations

- Use least-privilege CI tokens, isolated runners and protected branches; avoid making secrets available to untrusted pull requests.
- Preserve scanner output through the organization's approved evidence mechanism and separate approval from deployment.
- Prefer signed images, SBOMs and artifact attestations in a real system; review policy changes as code.
- This repository does not deploy anywhere, push containers, or modify a cloud account.

Validation: local policy tests and sample check only. Docker, Checkov and Trivy are not installed/run in the authoring environment.
