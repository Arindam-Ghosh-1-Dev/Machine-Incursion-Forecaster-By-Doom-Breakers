from flask import Flask, render_template, jsonify, request
from pathlib import Path
from werkzeug.utils import secure_filename
from engine import engine
from config import BASE_DIR, DEMO_PATH, DATA_DIR
app=Flask(__name__); app.config["MAX_CONTENT_LENGTH"]=100*1024*1024

@app.get("/")
def index(): return render_template("index.html")
@app.get("/api/demo")
def demo():
    try:
        n=engine.load(DEMO_PATH,"Bundled chronological demo (15–19 Apr 2020)")
        return jsonify({"ok":True,"rows":n,"source":engine.source_name,"first":str(engine.df.timestamp.iloc[0]),"last":str(engine.df.timestamp.iloc[-1])})
    except Exception as e: return jsonify({"ok":False,"error":str(e)}),400
@app.post("/api/upload")
def upload():
    f=request.files.get("file")
    if not f: return jsonify({"ok":False,"error":"Choose a CSV file."}),400
    name=secure_filename(f.filename or "uploaded.csv")
    path=DATA_DIR/"uploads"/name; path.parent.mkdir(exist_ok=True); f.save(path)
    try:
        n=engine.load(path,name); return jsonify({"ok":True,"rows":n,"source":name,"first":str(engine.df.timestamp.iloc[0]),"last":str(engine.df.timestamp.iloc[-1])})
    except Exception as e: return jsonify({"ok":False,"error":str(e)}),400
@app.post("/api/start")
def start():
    if engine.df is None: engine.load()
    engine.mode="running"
    return jsonify(engine.status())
@app.post("/api/step")
def step():
    try: return jsonify(engine.step(request.json.get("batch_size",60) if request.is_json else 60))
    except Exception as e: return jsonify({"error":str(e)}),400
@app.post("/api/decision")
def decision():
    action=(request.json or {}).get("action","continue")
    return jsonify(engine.decide(action))
@app.post("/api/reset")
def reset():
    engine.load(engine.loaded_path,engine.source_name)
    return jsonify(engine.status())
@app.get("/api/status")
def status(): return jsonify(engine.status())
if __name__=="__main__":
    print("Machine Incursion Forecaster: http://127.0.0.1:5000")
    app.run(host="127.0.0.1",port=5000,debug=False,threaded=True)
#end of app.py
