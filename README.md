# Fraud Risk Explorer

[![Live Demo on Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fraud-risk-explorer.streamlit.app/) · [**Live Demo**](https://fraud-risk-explorer.streamlit.app/)

**Explore how transfer behavior changes a model’s risk score.** This interactive Streamlit dashboard uses an Explainable Boosting Machine (EBM) to show how much each input contributes to a prediction. Change the transfer amount, recipient history, or recent activity and compare the results side by side with the remaining balance.

[Quick start](#quick-start) · [Model explanation](#how-to-read-the-score) · [Testing](#testing) · [Deployment](#deployment) · [PaySim experiments](#optional-paysim-experiments)

> **Educational simulation.** The model learns from 3,000 synthetic transfers. Use fictional inputs only. The scores have no validation against real transactions and should never guide payment decisions.

## Explore the dashboard

Start with **Routine transfer**, then select **New recipient**. The amount and recent activity stay fixed, so you can isolate the effect of recipient history. The third preset changes several inputs together.

| Preset | Transfer from $1,000 | First-time recipient | Prior transfers in 1 hour | Example score |
| --- | ---: | :---: | ---: | ---: |
| Routine transfer | $150 | No | 1 | 0.7% |
| New recipient | $150 | Yes | 1 | 4.7% |
| Large, frequent transfers | $950 | Yes | 8 | 90.7% |

These are example predictions from the bundled configuration. They describe individual simulated transfers. They do not measure model accuracy.

## Quick start

Use Python 3.12. Clone the repository or extract the ZIP and open the directory containing [app.py](app.py). The dashboard generates its training data locally and requires no API keys or dataset downloads.

```bash
git clone https://github.com/Hatimmz25/fraud-risk-explorer.git
cd fraud-risk-explorer
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS and Linux**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) and use the presets or enter a custom transfer. If the amount exceeds the starting balance, the app displays a warning and withholds the score. Press **Ctrl+C** in the terminal to stop the server.

## How to read the score

The dashboard fits an additive EBM with InterpretML using a fixed random seed of 42. Streamlit caches the fitted model so that editing a transfer only requires a new prediction.

| Model input | How it is calculated | Pattern built into the simulation |
| --- | --- | --- |
| Balance transferred | Transfer amount divided by starting balance | Risk rises above 85% |
| New recipient | Whether this is the first transfer to the recipient | Risk rises for a first transfer |
| Recent activity | Number of prior transfers in the last hour | Risk rises at six or more transfers |

The chart shows how the fitted model adjusts its baseline for the current transfer. **Teal bars** point left and lower the score. **Orange bars** point right and raise it. Longer bars indicate a larger effect on the log-odds scale.

The model adds the three contributions to its baseline log-odds and applies the sigmoid function to produce the displayed percentage. A contribution of +1 does **not** mean a one-percentage-point increase. Expand **How the model works** to inspect the baseline and total for your scenario.

## Testing

Run the [Streamlit smoke test](tests/smoke.py) from the repository root.

```powershell
# Windows PowerShell
.venv\Scripts\python.exe tests/smoke.py
```

```bash
# macOS and Linux
.venv/bin/python tests/smoke.py
```

The test checks that the initial view displays both metrics, a higher-risk scenario increases the score, and an over-balance transfer replaces the metrics with a warning.

## Deployment

To deploy on [Streamlit Community Cloud](https://share.streamlit.io/), connect GitHub and create an app using these settings.

| Setting | Value |
| --- | --- |
| Repository | `Hatimmz25/fraud-risk-explorer` or your fork |
| Branch | `main` |
| Entry point | `app.py` |
| Python | `3.12` |

Keep [requirements.txt](requirements.txt) and the [theme configuration](.streamlit/config.toml) in the repository. After deployment, compare the three presets to verify that the dashboard responds to changes.

## Optional PaySim experiments

This project adapts the original `Fraud_Detection_Project` snapshot. The dashboard replaces its five-row web model. The four [research scripts](experiments/) run independently and use a separate dataset and dependencies. The bundled [SHAP plot](reports/AI_Explanation_Graph.png) comes from those experiments. It does not explain the dashboard predictions.

<details>
<summary>Run the PaySim scripts locally</summary>

Place the PaySim CSV with its original headers at `data/paysim dataset.csv`. The dataset is excluded from the repository. The scripts load the entire CSV before sampling and require at least 100,000 rows. Back up the bundled plot if you want to preserve it, since the explanation script overwrites it.

From the repository root, run the following in PowerShell.

```powershell
.venv\Scripts\python.exe -m pip install -r experiments/requirements.txt
.venv\Scripts\python.exe experiments/data_preprocessing.py
.venv\Scripts\python.exe experiments/model_training.py
.venv\Scripts\python.exe experiments/model_explainability.py
.venv\Scripts\python.exe experiments/security_testing.py
```

The original experiment results have not been independently reproduced in this edition.

</details>
