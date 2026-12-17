# Machine Incursion Forecaster

> **Team Doom Breakers** | Predictive maintenance early-warning system

**One-line pitch:** Replays air-compressor sensor data and warns operators before failure-like conditions occur.

**Team members:** Arindam Ghosh, Ajoy Kumar Mitra, Rocky Banerjee, Neha Sharma

An experimental Flask application for chronological air-compressor sensor replay, model-based early-warning alerts, failure-condition alerts, and sensor-evidence explanations.

## What it does
- Replays timestamped CSV sensor rows in chronological order.
- Scores completed hourly windows using two Random Forest classifiers: an experimental next-48-hour reported-event warning model and a current reported-event-condition model.
- Pauses playback on an alert and waits for the operator.
- Shows sensor deviations against recent hourly history.
- Allows continuing after a warning or acknowledging an alert.

## Important scientific limitation
MetroPT-3 has only four broad reported failure/maintenance intervals. These are not exact physical failure-onset labels. The models are experimental; their training diagnostics are not independent validation. A high score is not a calibrated probability, a guaranteed 48-hour forecast, or proof of physical failure. The failure screen therefore says **failure-like condition detected**, not confirmed machine failure.

## Run on Windows
**Requirements:** Windows, Git, and a recent Python 3 (3.11 or newer recommended).

1. Clone the repository: `git clone https://github.com/Arindam-Ghosh-1-Dev/Machine-Incursion-Forecaster-By-Doom-Breakers.git`
2. Open the cloned folder.
3. Double-click `run.bat`. The script creates a virtual environment, installs dependencies and starts Flask. The trained model is already included, so no training is needed.
4. Open `http://127.0.0.1:5000` in your browser.

First-time dependency installation and (if you retrain) model training may take several minutes. Keep the terminal window open. The supplied model files are already included; run `python train_model.py` manually if you want to retrain them in your environment.

## Demo data
- `data/demo_chronological.csv`: original Event 1 replay (15–19 April 2020).
- `data/demo_event_3_prewarning_and_postevent.csv`: Event 3, beginning four days before the reported interval and continuing one day after.
- `data/demo_event_4_prewarning_and_postevent.csv`: Event 4, beginning four days before the reported interval and continuing one day after.

The Event 3 and Event 4 files were checked with the bundled model and trigger a pre-event warning in replay, followed by a failure-like condition alert during the reported interval. Observed warning timestamps in this bundled model are approximately 47 hours before the reported intervals. This is a demonstration on the same historical dataset used to train the model, **not independent validation** and not evidence of reliable future prediction. The full MetroPT-3 dataset (about 218 MB) is **not included** in this repository because of GitHub's file size limit (100 MB). To retrain the models, download MetroPT-3 from the UCI Machine Learning Repository, save it as `data/MetroPT3(AirCompressor).csv`, and run `python train_model.py`. The app itself runs without it.

## Upload your own CSV
Use the upload control. Required columns: `timestamp`, `Motor_current`, `Oil_temperature`, `TP2`, `TP3`, `H1`, `DV_pressure`, `COMP`, `DV_eletric`, `Towers`, `LPS`, `Pressure_switch`. Timestamps must be parseable. Rows are sorted chronologically; missing timestamps are dropped. Long time gaps are not filled with invented readings.

Ready-made test files are in the `sample_csv_for_upload/` folder. Upload any of them using the upload control.

## Playback controls
- Start / Pause: run or pause replay.
- Speed: controls how quickly batches are requested.
- Step: process the next batch manually.
- Warning: Continue without maintenance or record maintenance and continue.
- Failure-like condition: acknowledge and continue replay to inspect post-event readings, or stop replay at that point.

## Project structure
- `app.py`: Flask routes
- `engine.py`: sequential replay, state machine, alert decisions
- `incursion/features.py`: validation and hourly feature engineering
- `train_model.py`: labelled model training
- `templates/`, `static/`: frontend
- `data/`: event annotations and demo CSV files
- `models/`: generated model files and metadata
- `sample_csv_for_upload/`: demo CSV files to try the upload control

## Manual commands
```bat
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```
Optional: to retrain the models, add the full dataset as described in the Demo data section and run `python train_model.py`.

## Background and alert design
The supplied Doomsday-themed image is used as a subdued website background and as part of the cinematic alert panel. The product name remains **Machine Incursion Forecaster**.

## Why replay pauses
Alerts deliberately pause historical replay so an operator can review the evidence. On a failure-like alert, choose **Acknowledge & continue replay** to inspect the readings after the reported interval, or **Stop replay here**. A pause is not a sensor outage: this prototype replays a CSV and is not connected to physical sensors.

## Interpreting post-event readings
The source dataset continues to contain records after reported intervals. The compressor does not necessarily remain failed or switched off permanently; the recorded operating state changes. Low or zero values can indicate an off/unloaded operating state for a particular signal, rather than a disconnected sensor. The dataset does not provide a universal sensor-health/heartbeat flag, so this application cannot diagnose a broken sensor from a zero reading alone. Confirm sensor health using real device diagnostics in an actual installation.
