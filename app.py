"""
app.py
Flask web application — routes only. Business logic lives in analyzer.py.

Run:
    python app.py
Then open http://localhost:5000
No API keys or paid services required.
"""

from flask import Flask, request, jsonify, render_template
from analyzer import analyze_review, analyze_batch

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """POST { "text": "..." } -> sentiment result object"""
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "No review text provided."}), 400
    if len(text) > 5000:
        return jsonify({"error": "Review exceeds 5 000-character limit."}), 400
    try:
        result = analyze_review(text)
        result["text"] = text
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/batch", methods=["POST"])
def api_batch():
    """POST { "reviews": ["...", "..."] } -> { results: [...] }"""
    data = request.get_json(silent=True) or {}
    reviews = data.get("reviews") or []
    if not reviews:
        return jsonify({"error": "No reviews provided."}), 400
    if len(reviews) > 20:
        return jsonify({"error": "Batch limit is 20 reviews."}), 400
    results = analyze_batch([r.strip() for r in reviews if r.strip()])
    return jsonify({"results": results})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
