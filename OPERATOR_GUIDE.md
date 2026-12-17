# Operator guide: alerts and post-event replay

## Why does the screen stop updating at an alert?
The application intentionally pauses the chronological CSV replay when an alert threshold is reached. This gives the operator time to inspect the timestamp, model score and sensor evidence. It is not evidence that the physical sensor stopped working. The old failure dialog only acknowledged the condition and left replay stopped; this version offers **Acknowledge & continue replay** and **Stop replay here**.

## How to see what happened after a reported event
When the failure-like condition dialog appears, select **Acknowledge & continue replay**. The historical timeline will advance and the sensor cards will display the subsequent CSV readings. If you select **Stop replay here**, the replay remains stopped until reset.

## Why do readings change or become low after an event?
MetroPT-3 contains readings from an air production unit on a metro train. The reported event intervals are broad maintenance/failure annotations, not a record that the compressor was permanently removed from service. The data continues after these intervals. Compressor operating state can change after an event or maintenance: a low motor-current value may be consistent with an off/unloaded state; pressure and digital-state signals can also change with operating mode. A zero value is not automatically a dead sensor.

For Event 1, the source data's hourly means illustrate a state change:
- 24 hours before the reported interval: motor current about 0.65 A, oil temperature about 51.1 °C, TP2 about 0.49 bar, COMP active ratio about 0.80.
- During the reported interval: motor current about 5.59 A, oil temperature about 74.08 °C, TP2 about 8.50 bar, COMP active ratio about 0.01.
- 24 hours after the reported interval: motor current about 2.04 A, oil temperature about 62.01 °C, TP2 about 1.52 bar, COMP active ratio about 0.82.

These averages describe recorded operating behaviour; they do not prove a physical cause. The dataset does not supply a universal sensor-health heartbeat, so a zero or flat reading alone cannot establish sensor failure.

## What the model scores mean
The early-warning classifier was trained with labels derived from the 48 hours before four reported intervals. The current-condition classifier was trained to recognise hours inside those intervals. Because the dataset contains only four broad events and the included model was trained on the same historical dataset used by the demos, the scores are experimental and not calibrated probabilities. The demo lead times are retrospective illustrations, not independent performance estimates.

## Safety
This is a research prototype using historical CSV replay. It is not connected to live hardware, does not automatically stop a machine, and should not be used as the sole basis for shutdown or replacement decisions. A real deployment requires more labelled failures, event-wise chronological validation, calibrated risk thresholds, false-alarm analysis, sensor-health checks, and maintenance-engineer approval.
