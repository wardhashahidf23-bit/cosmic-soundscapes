from flask import Flask, render_template, request, jsonify, Response
from io import BytesIO
import soundfile as sf
from sound_generator import OBJECTS, display_data, generate_sound

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html", objects=OBJECTS, details=display_data())

@app.get("/api/object/<name>")
def object_info(name):
    if name not in OBJECTS:
        return jsonify({"error": "Unknown object"}), 404
    return jsonify(display_data()[name])

@app.post("/api/sound")
def make_sound():
    payload = request.get_json(silent=True) or {}
    name = payload.get("object")
    if name not in OBJECTS:
        return jsonify({"error": "Please choose a valid astronomical object."}), 400
    try:
        audio, sample_rate = generate_sound(OBJECTS[name], OBJECTS[name]["kind"])
        buffer = BytesIO()
        sf.write(buffer, audio, sample_rate, format="WAV", subtype="PCM_16")
        buffer.seek(0)
        return Response(buffer.getvalue(), mimetype="audio/wav",
                        headers={"Cache-Control": "no-store"})
    except Exception as exc:
        app.logger.exception("Audio generation failed")
        return jsonify({"error": "Audio generation failed. Please try again."}), 500

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    # Local development only. For public deployment, use a production WSGI server.
    app.run(host="127.0.0.1", port=5000, debug=True)
