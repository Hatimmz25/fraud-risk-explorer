# Fraud Risk Explorer

Explore how an Explainable Boosting Machine scores a transfer. The Streamlit dashboard updates as you edit the amount, recipient history and recent activity. Each feature has a separate contribution to the model’s log-odds.

**Educational demo · Synthetic data · No payment processing**

## Run locally

Extract the ZIP, open the folder containing app.py in VS Code and run these commands in PowerShell with Python 3.12 installed.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501. Stop the server with Ctrl+C. Run the interface checks with `.venv\Scripts\python.exe tests/smoke.py`.

## Try a comparison

Start with $1,000 and a $150 transfer. Raise the amount to $950, select a first-time recipient, then increase prior transfers to eight. Watch the contribution table after each change. Amounts above the balance trigger a warning.

The app generates 3,000 examples with seed 42 and caches the fitted model. The simulation raises the chance of a positive label for transfers above 85% of the balance, new recipients and six or more prior transfers. These assumptions drive the score. It has no validation on real transactions. Enter fictional values only.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository named `fraud-risk-explorer`. Upload the extracted contents so `app.py` and `requirements.txt` appear at the repository root on branch `main`. Keep local data and .venv out of Git.
2. Sign in at [Community Cloud](https://share.streamlit.io/) and connect GitHub.
3. Choose **Create app**, then the option to deploy from GitHub. Select your repository, branch `main` and main file `app.py`.
4. Under **Advanced settings**, select Python 3.12. No secrets or external datasets are required.
5. Click **Deploy**. Once running, repeat the comparison above and copy your app URL.

[Deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Optional PaySim experiments

This edition adapts the supplied Fraud_Detection_Project snapshot. Its original five-row web model was replaced. The four original research scripts live in `experiments/` and train independently of the dashboard. The bundled [SHAP image](reports/AI_Explanation_Graph.png) belongs to those experiments.

The PaySim CSV is absent. For local research, place a full PaySim CSV with its original headers at `data/paysim dataset.csv` and run from the repository root.

```powershell
.venv\Scripts\python.exe -m pip install -r experiments/requirements.txt
.venv\Scripts\python.exe experiments/data_preprocessing.py
.venv\Scripts\python.exe experiments/model_training.py
.venv\Scripts\python.exe experiments/model_explainability.py
.venv\Scripts\python.exe experiments/security_testing.py
```

These scripts load the CSV before sampling and require at least 100,000 rows for the largest sample. The explanation script overwrites the bundled graph. Their results have not been reproduced in this edition.
