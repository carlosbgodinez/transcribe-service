from flask import jsonify, make_response
import functions_framework, tempfile, os, whisper
from datetime import datetime

MAX_FILE_SIZE = 32 * 1024 * 1024

@functions_framework.http
def transcribe_http(request):
    # Manejo de preflight (OPTIONS)
    if request.method == "OPTIONS":
        response = make_response("", 204)
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return response

    try:
        if 'file' not in request.files:
            response = make_response(jsonify({"error": "No file uploaded"}), 400)
        else:
            allowed_extensions = {"mkv", "mp4", "wav", "mp3"}
            file = request.files["file"]

            if "." not in file.filename:
                response = make_response(jsonify({"error": "File has no extension"}), 400)
            else:
                extension = file.filename.rsplit(".", 1)[1].lower()
                if extension not in allowed_extensions:
                    response = make_response(jsonify({"error": f"Extension not supported: .{extension}"}), 400)
                else:
                    # Validar tamaño
                    file.seek(0, os.SEEK_END)
                    size = file.tell()
                    file.seek(0)
                    if size > MAX_FILE_SIZE:
                        response = make_response(jsonify({"error": "File too large. Max 32MB allowed"}), 400)
                    else:
                        print("Inicio:", file.filename, datetime.now())
                        result = None
                        if extension in {"mkv", "mp4"}:
                            video_bytes = file.read()
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
                                tmp.write(video_bytes)
                                tmp.flush()
                                output_filename = tmp.name
                            model = whisper.load_model("base")
                            result = model.transcribe(output_filename)
                            if os.path.exists(output_filename):
                                os.remove(output_filename)
                        elif extension in {"wav", "mp3"}:
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                                file.save(tmp.name)
                                audio_path = tmp.name
                            model = whisper.load_model("base")
                            result = model.transcribe(audio_path)
                            if os.path.exists(audio_path):
                                os.remove(audio_path)
                        print("Fin:", file.filename, datetime.now())
                        response = make_response(jsonify({"message": result["text"]}), 200)

        # Agregar encabezados CORS a todas las respuestas
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return response

    except Exception as e:
        response = make_response(jsonify({"error": f"Unexpected error: {str(e)}"}), 500)
        response.headers.add("Access-Control-Allow-Origin", "*")
        return response
