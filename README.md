# Utilix

Utilix is a simulator for the meter-to-bill exception workflow. This repository
contains the initial application skeleton; workflow logic will be added in
subsequent build prompts.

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

## Run the app

```bash
streamlit run app.py
```

## Run tests

```bash
pytest
```

## Folder map

```text
app.py                  Home page
pages/                  Eight Streamlit workflow pages
assets/                 Utilix logo
data/                   Synthetic data generation module
engine/                 Workflow, knowledge, and UI modules
knowledge/              Knowledge repository (created in a later prompt)
tests/                  Automated tests
.streamlit/config.toml  Purple-and-white theme
requirements.txt        Runtime and test dependencies
run_demo.sh             Create an environment, install, and launch the app
```
