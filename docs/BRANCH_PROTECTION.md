# Branch Protection Setup

## Target Branch
- `main`

## Required Status Checks
- `backend`
- `frontend`
- `security-audit`
- `e2e`

## Gate-Reihenfolge
- `backend` -> `frontend` -> `e2e`
- `security-audit` muss vor `e2e` und vor Deploy-Jobs gruen sein.

## Protection Rules
- Require pull request before merge.
- Require approvals (mindestens 1).
- Dismiss stale approvals when new commits are pushed.
- Require branches to be up to date before merge.
- Restrict direct pushes to `main`.

## Deployment Environments
- `staging` environment:
  - optional reviewer gate
  - used by `deploy-staging` job on `main`
- `production` environment:
  - mandatory reviewer/approval gate
  - used by `deploy-prod` job on `v*` tags

## Release Tag Policy
- Nur Release-Owner darf `v*` Tags setzen.
- Kein `v1.0.0` Tag ohne:
  - gruenes CI
  - freigegebene Staging-UAT
  - dokumentiertes Go/No-Go
