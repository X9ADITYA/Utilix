# Utilix

Utilix is an interactive training prototype for utility meter-to-bill operations. Learners explore the Digital Operations Manager role, shadow a case, investigate synthetic readings, review a recommendation, and see the result at a simulated billing gate. The Knowledge Hub and local question answering work without a hosted AI provider.

All customers, readings, tariffs and business policies are examples for training. Utilix is not connected to a utility or a payment system, and its rules are not a representation of any particular utility's policies.

## Run the React learning experience with the Streamlit simulator

On Windows, with Python 3.10 and Node.js installed, run from PowerShell:

```powershell
cd D:\Utilix-combined
powershell -ExecutionPolicy Bypass -File .\run_hybrid.ps1
```

Open **http://localhost:5174/experience.html**. The launcher starts the React frontend, the preserved Streamlit simulator on port 8504, and a local coach bridge on port 8505. Temporary files, the virtual environment, frontend dependencies and package cache are under the project directory on D:. The Streamlit simulator is also directly available at http://localhost:8504/.

React and the embedded simulator keep separate session state. The guided story asks the learner to choose the matching mission in the simulator; it does not silently copy or submit their answers. The simulator stays mounted when the learner switches sections, but a browser reload can reset in-memory progress. The coach bridge never sends provider credentials to the browser and uses local knowledge when no provider is configured.

For deployment the frontend needs an HTTPS-accessible simulator endpoint and, if the React coach is desired, a properly secured hosted coach API. `VITE_STREAMLIT_URL` and `VITE_COACH_API_URL` are frontend build-time settings. The included coach bridge binds only to localhost; it is intended for local demonstrations, not as an authenticated public service. Do not deploy a public frontend configured to point to `localhost`, which would refer to the visitor's computer.

## Run locally on Windows

Python 3.10 is used for the verified environment. In PowerShell, from the project directory on D::

```powershell
cd D:\Utilix-combined
New-Item -ItemType Directory -Force .tmp | Out-Null
$env:TEMP = 'D:\Utilix-combined\.tmp'
$env:TMP = 'D:\Utilix-combined\.tmp'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal. Keep the terminal running while using the app. Set `TEMP` and `TMP` in each new PowerShell session when C: space is limited; package caches are disabled in the command above. On later runs, `powershell -ExecutionPolicy Bypass -File .\run_windows.ps1` starts the existing environment and keeps its temporary files under the project directory. It installs dependencies only when creating the virtual environment for the first time.

On macOS or Linux, create a virtual environment using `python3 -m venv .venv`, activate it, install `requirements.txt`, then run `streamlit run app.py`.

## Run the checks

```powershell
$env:TEMP = 'D:\Utilix-combined\.tmp'
$env:TMP = 'D:\Utilix-combined\.tmp'
.\.venv\Scripts\python.exe -m pytest -q
```

Requirements pin the direct Python package versions tested for this prototype. The React learning frontend is `experience.html`; the team's original React entry remains `index.html`, and the working Python simulator is the Streamlit app at `app.py`.

## Deploy a demo

For Streamlit Community Cloud or another Streamlit host:

1. Push the intended branch, including the `assets`, `components`, `data`, `engine`, `knowledge`, `pages`, `.streamlit`, `app.py`, and `requirements.txt` files, to a repository available to the host.
2. Create an app pointing at that repository and branch, with **`app.py`** as its entry point and Python 3.10 selected if offered.
3. Set optional provider credentials using the host's secret-management interface; never commit them to the repository. No credentials are needed for the local knowledge and simulation paths.
4. After deployment, open the role, run a synthetic case, submit a review, check billing, and ask the Knowledge Hub a question. Verify the optional provider separately if one is configured.

Deployment requires a repository and hosting account; these instructions do not publish the app automatically. Streamlit session state is tied to a browser session unless a separate persistence feature is explicitly configured; do not assume a hosted app stores trainee progress permanently. The app has no built-in authentication and is intended for a synthetic-data demo. Use appropriate authentication, storage, access controls and utility review before handling real customer information or relying on decisions operationally.

## Optional AI

Set `RUNWARE_API_KEY` in the server environment to enable Runware (the preferred provider), and optionally `GEMINI_API_KEY` for fallback. The default Runware model is `google:gemma@4-31b`. Hosted AI is enabled by default when a provider is configured; the sidebar setting can turn it off. The server sends the submitted question or selected learning context to the provider when a hosted feature is used; use synthetic data only. Availability, quotas and charges depend on the provider and account. A configured key alone does not prove that the provider is available; the app can use local knowledge responses when the hosted service fails.

Rotate any API key that has been disclosed in chat or another public location before using it in a deployment. Do not include keys in screenshots, source code, repository files, or issue reports.

## Project layout

```text
app.py                  Home and billing-cycle setup
pages/                  Role, simulator, practice and knowledge pages
assets/                 Original Utilix logo and coach art
components/             Right-click explanation controls
data/                   Synthetic data generation
engine/                 Detection, billing, learning and retrieval logic
knowledge/              Local lessons, glossary and decision guidance
tests/                  Functional and workflow checks
docs/                   Research, product plan and implementation status
.streamlit/config.toml  App theme and navigation configuration
```
