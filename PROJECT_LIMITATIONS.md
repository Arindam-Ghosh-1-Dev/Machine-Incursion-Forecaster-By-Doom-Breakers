# Model limitations and responsible interpretation

- The four available annotations are broad reported maintenance/failure intervals, not exact verified physical failure onset times.
- The 48-hour model target means a reported interval is scheduled to begin within the next 48 hours according to those annotations.
- The current-condition model target means the timestamp falls inside a reported interval.
- The supplied demo is a historical slice around Event 1, and the model was trained using the full source dataset, including this event. Therefore the demo is a functional workflow demonstration, not an independent test of generalisation.
- The classifiers use hourly aggregate and rolling features. They do not infer a physical causal mechanism.
- Model scores are not calibrated probabilities. A high score is not a guarantee.
- Sensor explanations compare the current hourly value with recent historical behaviour. They are evidence of deviation, not proof that a sensor caused a failure.
- A real deployment needs more independently labelled failure episodes, event-wise chronological validation, calibration, false-alarm analysis, and verification with maintenance records.
