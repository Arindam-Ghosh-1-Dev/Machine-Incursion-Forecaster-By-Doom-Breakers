@echo off
cd /d "%~dp0"
if not exist venv (
    python -m venv venv
)
call venv\Scripts\activate.bat
pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed. Check your internet connection and Python installation.
    pause
    exit /b 1
)
if not exist models\incursion_models.joblib (
    echo Training models from the full MetroPT-3 dataset. This may take several minutes...
    python train_model.py
    if errorlevel 1 (
        echo Model training failed. Read the error above.
        pause
        exit /b 1
    )
)
python app.py
pause
