"""
Flask API application for the Cloudflare AI Crawler.
"""

import logging
import os
from flask import Flask, jsonify, request
from flask_cors import CORS

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.route("/api/v1/crawl", methods=["POST"])
def crawl():
    """
    Endpoint to trigger crawling of URLs.

    Request body:
    {
        "urls": ["url1", "url2", ...]
    }
    """
    try:
        data = request.get_json()
        urls = data.get("urls", [])

        if not urls:
            return jsonify({"error": "No URLs provided"}), 400

        # TODO: Implement crawling logic
        logger.info(f"Crawling {len(urls)} URLs")

        return jsonify(
            {"status": "processing", "urls": urls}
        ), 202

    except Exception as e:
        logger.error(f"Error in /crawl endpoint: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/embeddings", methods=["POST"])
def generate_embeddings():
    """
    Endpoint to generate embeddings for content.

    Request body:
    {
        "content": "text content"
    }
    """
    try:
        data = request.get_json()
        content = data.get("content", "")

        if not content:
            return jsonify({"error": "No content provided"}), 400

        # TODO: Generate embeddings
        logger.info("Generating embeddings")

        return jsonify({"status": "processing"}), 202

    except Exception as e:
        logger.error(f"Error in /embeddings endpoint: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 5000)),
        debug=os.getenv("DEBUG", False),
    )
