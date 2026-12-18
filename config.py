from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"
DEMO_PATH = DATA_DIR / "demo_chronological.csv"
RAW_PATH = DATA_DIR / "MetroPT3(AirCompressor).csv"
EVENTS_PATH = DATA_DIR / "reported_failure_intervals.csv"
MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)
ANALOGUE = ["Motor_current", "Oil_temperature", "TP2", "TP3", "H1", "DV_pressure"]
DIGITAL = ["COMP", "DV_eletric", "Towers", "LPS", "Pressure_switch"]
SENSORS = ANALOGUE + DIGITAL
#end of the code
