import json
import os
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static')
DB_FILE = 'ideas_db.json'

def load_ideas():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_ideas(ideas):
    with open(DB_FILE, 'w') as f:
        json.dump(ideas, f, indent=2)

@app.route('/')
def home():
    return send_from_directory('static', 'index.html')

@app.route('/api/ideas', methods=['GET', 'POST'])
def handle_ideas():
    if request.method == 'GET':
        ideas = load_ideas()
        ideas.sort(key=lambda x: x.get('votes', 0), reverse=True)
        return jsonify(ideas)

    if request.method == 'POST':
        data = request.get_json() or {}
        title = data.get('title', '').strip()
        author = data.get('author', '').strip()
        category = data.get('category', '').strip()
        description = data.get('description', '').strip()

        if not title or not author or not category or not description:
            return jsonify({'error': 'All fields are required.'}), 400

        ideas = load_ideas()
        new_idea = {
            'id': str(uuid.uuid4()),
            'title': title,
            'author': author,
            'category': category,
            'description': description,
            'votes': 1,
            'created_at': datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
        }
        ideas.append(new_idea)
        save_ideas(ideas)
        return jsonify(new_idea), 201

@app.route('/api/ideas/<idea_id>/upvote', methods=['POST'])
def upvote_idea(idea_id):
    ideas = load_ideas()
    for idea in ideas:
        if idea['id'] == idea_id:
            idea['votes'] = idea.get('votes', 0) + 1
            save_ideas(ideas)
            return jsonify({'id': idea_id, 'votes': idea['votes']})
    return jsonify({'error': 'Idea not found'}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
