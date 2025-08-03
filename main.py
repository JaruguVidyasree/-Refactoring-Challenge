from flask import Flask, request, jsonify, redirect
from datetime import datetime
import string, random

app = Flask(__name__)

# In-memory database
url_map = {}

def generate_short_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

@app.route('/')
def health_check():
    return jsonify({"status": "ok"}), 200

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    original_url = data.get('url')

    if not original_url or not original_url.startswith(('http://', 'https://')):
        return jsonify({"error": "Invalid URL"}), 400

    short_code = generate_short_code()
    while short_code in url_map:
        short_code = generate_short_code()

    url_map[short_code] = {
        'original_url': original_url,
        'created_at': datetime.utcnow(),
        'clicks': 0
    }

    return jsonify({
        "short_code": short_code,
        "short_url": f"http://localhost:5000/{short_code}"
    }), 201

@app.route('/<short_code>')
def redirect_url(short_code):
    if short_code in url_map:
        url_map[short_code]['clicks'] += 1
        return redirect(url_map[short_code]['original_url'], code=302)
    return jsonify({"error": "Short URL not found"}), 404

@app.route('/api/stats/<short_code>')
def stats(short_code):
    if short_code in url_map:
        entry = url_map[short_code]
        return jsonify({
            "url": entry['original_url'],
            "clicks": entry['clicks'],
            "created_at": entry['created_at'].isoformat()
        }), 200
    return jsonify({"error": "Short URL not found"}), 404
