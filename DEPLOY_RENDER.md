# Render Deploy Guide (Backend)

## One-time setup

1. Open Render and click **New +** -> **Blueprint**.
2. Select repo: `adarshshsingh/quiet-hours-backend`.
3. Render detects `render.yaml` and creates `quiet-hours-backend` service.

## Required env updates

In Render service settings, change:
- `CORS_ORIGINS` to your real Netlify URL
  - Example: `https://quiet-hours-frontend.netlify.app`

## Health check

- Endpoint: `/api/health`
- Expected response: `{"status":"ok"}`

## Connect frontend

In Netlify (frontend), set env variable:
- `VITE_API_BASE=https://<your-render-service>.onrender.com/api`

Then trigger a Netlify redeploy.

## Local run reminder

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```
