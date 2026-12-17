from flask import Flask, request, jsonify, send_file

app = Flask(__name__)


import model
import logic
import io


_analysis_logic = logic.AnalysisLogic()

@app.route("/data/stats", methods=['GET'])
def get_stats():
    try:
        file_id = request.args.get('file_id', type=int)
        if file_id is None:
            return jsonify({"error": "file_id parameter is required"}), 400
        stats = _analysis_logic.get_stats(file_id)
        return jsonify(stats), 200
    except logic.NotFoundException as ex:
        return jsonify({"error": str(ex)}), 404

@app.route("/upload", methods=['POST'])
def upload():
    try:
        file = request.files.get('file')
        if file is None:
            return jsonify({"error": "No file provided"}), 400
        uploaded_file = model.UploadedFile(
            filename=file.filename,
            content_type=file.content_type,
            data=file.read()
        )
        analysis_id = _analysis_logic.upload(uploaded_file)
        return jsonify({"file_id": uploaded_file.id, "analysis_id": analysis_id}), 201
    except logic.UnsupportedFileTypeException as ex:
        return jsonify({"error": str(ex)}), 415

@app.route("/data/clean", methods=['GET'])
def get_clean_data():
    try:
        file_id = request.args.get('file_id', type=int)
        if file_id is None:
            return jsonify({"error": "file_id parameter is required"}), 400
        df_cleaned = _analysis_logic.get_clean_data(file_id)
        return jsonify(df_cleaned.to_dict('records')), 200
    except logic.NotFoundException as ex:
        return jsonify({"error": str(ex)}), 404

@app.route("/data/plot", methods=['GET'])
def get_plot():
    try:
        file_id = request.args.get('file_id', type=int)
        if file_id is None:
            return jsonify({"error": "file_id parameter is required"}), 400
        plot_bytes = _analysis_logic.get_plot(file_id)
        return send_file(io.BytesIO(plot_bytes), mimetype='image/png', as_attachment=False, download_name=f'plot_{file_id}.png')
    except logic.NotFoundException as ex:
        return jsonify({"error": str(ex)}), 404
