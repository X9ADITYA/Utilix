# Utilix Cloudflare AI Worker

This Worker is an optional replacement for the local coach bridge; it does not host Streamlit or the Python simulation. Firebase Hosting continues to serve the frontend. Its requests are limited to the Utilix production origins, and `/api/coach` requires an ID token from Firebase project `utilix-7b1c1`. The Worker verifies the token signature against Google's securetoken JWK endpoint plus issuer, audience, subject, expiration, issued-at and auth-time claims; it does not check token revocation. It includes approximate per-location limits (8 requests per user per minute and 20 per IP per minute) and bounded request sizes. These controls reduce abuse but are not a strict global spending cap or proof against automated account creation. Cloudflare Workers AI's free daily quota can be exhausted.

The Worker uses the free-eligible `@cf/meta/llama-3.1-8b-instruct-fast` model. No provider key is in the client or repository. Responses are labelled `Cloudflare Workers AI`. For the two sample cases and manager cases, facts are server-selected; a client cannot supply different case facts. Manager cases are bundled from `src/managerCases.js`, validate case IDs and choice IDs, and avoid explicitly passing the answer key to the model before an answer is submitted. Interactive highlight actions currently apply only to the two original sample cases. Knowledge answers draw from the bundled `knowledge/topics.json`. The Worker can return errors; it does not mislabel local fallback as hosted AI.

## Test and deploy

Prerequisite: Wrangler v4.36+ authenticated to the intended Cloudflare account. On this machine it is at `D:\Utilix-cloudflare-tools\node_modules\.bin\wrangler.cmd`. From the repository root:

```powershell
D:\Utilix-cloudflare-tools\node_modules\.bin\wrangler.cmd deploy --dry-run --outdir D:\Utilix-cloudflare-tools\build --config cloudflare-ai\wrangler.jsonc
Copy-Item D:\Utilix-cloudflare-tools\build\worker.js D:\Utilix-cloudflare-tools\build\worker.mjs -Force
node --test cloudflare-ai\worker.test.mjs
```

To actually deploy, remove the dry-run flag after validating configuration. Deployment requires Worker access and a workers.dev subdomain or an authorized route. Set `VITE_COACH_API_URL` to the resulting HTTPS `/api/coach` endpoint in the frontend build, then pass the current Firebase ID token as a Bearer token on POST requests. Restrict the origin and project IDs if the deployment domain/project changes. Do not set the existing browser-facing URL to a Runware secret or expose server credentials. After deployment, test unauthenticated rejection, a real signed-in user, CORS, knowledge follow-ups, both cases, assessment feedback, limits and AI quota before updating the live frontend.
