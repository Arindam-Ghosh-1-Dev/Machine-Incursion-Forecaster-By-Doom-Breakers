# Machine Incursion Forecaster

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
1. Extract this ZIP.
2. Open the extracted folder.
3. Double-click `run.bat`. The script creates a virtual environment, installs dependencies, trains models from the bundled full dataset if needed, and starts Flask.
4. Open `http://127.0.0.1:5000` in your browser.

First-time dependency installation and (if you retrain) model training may take several minutes. Keep the terminal window open. The supplied model files are already included; run `python train_model.py` manually if you want to retrain them in your environment.

## Demo data
- `data/demo_chronological.csv`: original Event 1 replay (15–19 April 2020).
- `data/demo_event_3_prewarning_and_postevent.csv`: Event 3, beginning four days before the reported interval and continuing one day after.
- `data/demo_event_4_prewarning_and_postevent.csv`: Event 4, beginning four days before the reported interval and continuing one day after.

The Event 3 and Event 4 files were checked with the bundled model and trigger a pre-event warning in replay, followed by a failure-like condition alert during the reported interval. Observed warning timestamps in this bundled model are approximately 47 hours before the reported intervals. This is a demonstration on the same historical dataset used to train the model, **not independent validation** and not evidence of reliable future prediction. The full original dataset is also included at `data/MetroPT3(AirCompressor).csv` so models can be retrained.

## Upload your own CSV
Use the upload control. Required columns: `timestamp`, `Motor_current`, `Oil_temperature`, `TP2`, `TP3`, `H1`, `DV_pressure`, `COMP`, `DV_eletric`, `Towers`, `LPS`, `Pressure_switch`. Timestamps must be parseable. Rows are sorted chronologically; missing timestamps are dropped. Long time gaps are not filled with invented readings.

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
- `data/`: full dataset, event annotations, and demo CSV
- `models/`: generated model files and metadata

## Manual commands
```bat
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python train_model.py
python app.py
```

## Background and alert design
The supplied Doomsday-themed image is used as a subdued website background and as part of the cinematic alert panel. The product name remains **Machine Incursion Forecaster**.

## Why replay pauses
Alerts deliberately pause historical replay so an operator can review the evidence. On a failure-like alert, choose **Acknowledge & continue replay** to inspect the readings after the reported interval, or **Stop replay here**. A pause is not a sensor outage: this prototype replays a CSV and is not connected to physical sensors.

## Interpreting post-event readings
The source dataset continues to contain records after reported intervals. The compressor does not necessarily remain failed or switched off permanently; the recorded operating state changes. Low or zero values can indicate an off/unloaded operating state for a particular signal, rather than a disconnected sensor. The dataset does not provide a universal sensor-health/heartbeat flag, so this application cannot diagnose a broken sensor from a zero reading alone. Confirm sensor health using real device diagnostics in an actual installation.
