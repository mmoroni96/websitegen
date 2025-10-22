from flask import Flask, render_template, request, jsonify, send_file
from openai import OpenAI
import os, zipfile, tempfile

app = Flask(__name__)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    prompt = request.json.get("prompt")
    if not prompt:
        return jsonify({"error": "Prompt mancante"}), 400

    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=f"Crea un sito web realistico con Bootstrap 5 basato su questo prompt: {prompt}.                    Includi index.html, style.css e opzionalmente script.js.                    Fornisci solo il codice di ciascun file in blocchi ben separati con tag come FILE:index.html, FILE:style.css, ecc."
        )

        text_output = response.output_text

        # Parsing semplice dei blocchi generati
        files = {}
        current_file = None
        for line in text_output.splitlines():
            if line.strip().startswith("FILE:"):
                current_file = line.strip().split("FILE:")[1].strip()
                files[current_file] = ""
            elif current_file:
                files[current_file] += line + "\n"

        if not files:
            return jsonify({"error": "Impossibile estrarre i file dal testo generato"}), 500

        tmp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(tmp_dir, "sito_generato.zip")

        with zipfile.ZipFile(zip_path, "w") as zipf:
            for filename, content in files.items():
                file_path = os.path.join(tmp_dir, filename)
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content.strip())
                zipf.write(file_path, filename)

        return send_file(zip_path, as_attachment=True, download_name="sito_generato.zip")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))