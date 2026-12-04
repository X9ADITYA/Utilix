# Utilix

Utilix simulates the meter-to-bill exception workflow using entirely synthetic
data. It detects missing, negative, and unusually high readings, explains the
business impact, records human decisions, and releases only validated readings
to a simulated billing run.

## Install

Use Python 3.10 or newer:

```bash
python -m venv .venv
```

Activate the virtual environment, then install the dependencies. On Windows
PowerShell:

```bash
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the app offline

```bash
streamlit run app.py
```

The app and its knowledge repository run locally. An optional language-model
key can be configured for Ask Utilix or explanation rewrites. For Gemini, set
`GEMINI_API_KEY` in the server environment before starting Streamlit and turn
on **Use optional hosted AI wording** in the sidebar. Utilix prefers Gemini 3.5
Flash-Lite when configured. Core simulation and the local knowledge fallback
are available offline.

## Run tests

```bash
pytest
```

## Folder map

```text
app.py                  Home page and Control Room
pages/                  Exception review, billing, challenge, learning, and reference screens
assets/                 Utilix logo
data/                   Deterministic synthetic data generation
engine/                 Detection, explanations, billing, decisions, learning, and copilot
knowledge/              Local glossary, process, technical, decision, and scenario content
tests/                  Automated tests
.streamlit/config.toml  Purple-and-white theme
requirements.txt        Runtime and test dependencies
run_demo.sh             Create an environment, install, and launch the app
```

The tariff is synthetic and for demonstration only. No real utility or
customer data is included.

Set `RUNWARE_API_KEY` in the server environment to enable the Runware backup
when Gemini fails. Runware requests may use paid credits.
