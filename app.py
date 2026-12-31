"""Aplikasi Kriptografi Klasik - backend Flask (routing & API)."""
import base64
import os
import tempfile
from pathlib import Path

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   send_file, url_for)

from ciphers import CipherError
from services.file_manager import FileManager
from services.processor import process
from services.registry import ALGORITHMS

BASE_DIR = Path(__file__).resolve().parent


def create_app(upload_dir=None, output_dir=None) -> Flask:
    # Berkas statis ada di public/static: dilayani CDN di Vercel, dan oleh Flask saat dijalankan lokal.
    app = Flask(__name__, static_folder=str(BASE_DIR / "public" / "static"), static_url_path="/static")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB (Vercel membatasi body request ±4,5 MB)
    if os.environ.get("VERCEL") and not (upload_dir or output_dir):
        tmp = Path(tempfile.gettempdir()) / "kripto_app"  # di Vercel hanya /tmp yang dapat ditulis
        upload_dir, output_dir = tmp / "uploads", tmp / "outputs"
    fm = FileManager(upload_dir or BASE_DIR / "uploads", output_dir or BASE_DIR / "outputs")
    app.config["FILE_MANAGER"] = fm

    @app.context_processor
    def inject_globals():
        return {"algorithms": ALGORITHMS}

    @app.route("/")
    def home():
        return render_template("home.html", active="home")

    @app.route("/cipher/<slug>")
    def cipher_page(slug):
        if slug not in ALGORITHMS:
            abort(404)
        return render_template("cipher.html", slug=slug, algo=ALGORITHMS[slug], active=slug)

    @app.route("/api/process", methods=["POST"])
    def api_process():
        fm.cleanup()
        form = request.form
        upload = None
        f = request.files.get("file")
        if f and f.filename:
            upload = (f.filename, f.read())
        try:
            result = process(fm, form.get("algorithm", ""), form.get("mode", ""),
                             form.get("key", ""), form.get("text", ""),
                             form.get("input_format", "text"), upload)
        except CipherError as exc:
            return jsonify(ok=False, error=str(exc)), 400
        result["download_url"] = url_for("download", file_id=result["file_id"])
        # Salinan hasil ikut dikirim agar unduhan tetap jalan di lingkungan serverless
        # (permintaan berikutnya bisa dilayani instance lain yang tidak punya berkas di /tmp).
        found = fm.get_output(result["file_id"])
        if found and found[0].stat().st_size <= 3 * 1024 * 1024:
            result["file_b64"] = base64.b64encode(found[0].read_bytes()).decode()
        return jsonify(ok=True, **result)

    @app.route("/api/reset", methods=["POST"])
    def api_reset():
        data = request.get_json(silent=True) or {}
        fm.delete_output(data.get("file_id", ""))
        return jsonify(ok=True)

    @app.route("/download/<file_id>")
    def download(file_id):
        found = fm.get_output(file_id)
        if not found:
            abort(404)
        path, name = found
        return send_file(path, as_attachment=True, download_name=name)

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(ok=False, error="Ukuran file melebihi batas 16 MB."), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
