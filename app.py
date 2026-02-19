"""
Notes API - Simple REST API for managing notes
Backend: Flask
Database: SQLite
"""

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB_FILE = 'notes.db'

def init_db():
    """Initialize database with notes table"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Serve the web interface"""
    html = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Notes API</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 2rem;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 2rem;
            font-size: 2.5rem;
        }
        .form {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        input, textarea {
            width: 100%;
            padding: 0.75rem;
            margin-bottom: 1rem;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 1rem;
            font-family: inherit;
        }
        input:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        textarea {
            min-height: 120px;
            resize: vertical;
        }
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 0.75rem 2rem;
            border-radius: 8px;
            font-size: 1rem;
            cursor: pointer;
            font-weight: 600;
            transition: background 0.2s;
        }
        button:hover {
            background: #5568d3;
        }
        .btn-danger {
            background: #e74c3c;
        }
        .btn-danger:hover {
            background: #c0392b;
        }
        .notes {
            display: grid;
            gap: 1rem;
        }
        .note {
            background: white;
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .note-header {
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 0.5rem;
        }
        .note-title {
            font-size: 1.25rem;
            font-weight: 600;
            color: #333;
        }
        .note-date {
            color: #666;
            font-size: 0.85rem;
        }
        .note-content {
            color: #555;
            line-height: 1.6;
            margin-bottom: 1rem;
            white-space: pre-wrap;
        }
        .note-actions {
            display: flex;
            gap: 0.5rem;
        }
        .note-actions button {
            padding: 0.5rem 1rem;
            font-size: 0.9rem;
        }
        .empty {
            text-align: center;
            color: white;
            padding: 3rem;
            font-size: 1.1rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📝 Notes API</h1>
        
        <div class="form">
            <input type="text" id="noteTitle" placeholder="Note title..." />
            <textarea id="noteContent" placeholder="Note content..."></textarea>
            <button onclick="createNote()">Create Note</button>
        </div>
        
        <div id="notes" class="notes"></div>
    </div>
    
    <script>
        let editingId = null;
        
        async function loadNotes() {
            const res = await fetch('/api/notes');
            const notes = await res.json();
            const container = document.getElementById('notes');
            
            if (notes.length === 0) {
                container.innerHTML = '<div class="empty">No notes yet. Create your first note above!</div>';
                return;
            }
            
            container.innerHTML = notes.map(note => `
                <div class="note" id="note-${note.id}">
                    <div class="note-header">
                        <div class="note-title">${escapeHtml(note.title)}</div>
                        <div class="note-date">${new Date(note.created_at).toLocaleString()}</div>
                    </div>
                    <div class="note-content">${escapeHtml(note.content)}</div>
                    <div class="note-actions">
                        <button onclick="editNote(${note.id})">Edit</button>
                        <button class="btn-danger" onclick="deleteNote(${note.id})">Delete</button>
                    </div>
                </div>
            `).join('');
        }
        
        async function createNote() {
            const title = document.getElementById('noteTitle').value.trim();
            const content = document.getElementById('noteContent').value.trim();
            
            if (!title || !content) {
                alert('Please fill in both title and content');
                return;
            }
            
            const res = await fetch('/api/notes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, content })
            });
            
            if (res.ok) {
                document.getElementById('noteTitle').value = '';
                document.getElementById('noteContent').value = '';
                loadNotes();
            }
        }
        
        async function editNote(id) {
            const note = await (await fetch(`/api/notes/${id}`)).json();
            document.getElementById('noteTitle').value = note.title;
            document.getElementById('noteContent').value = note.content;
            editingId = id;
            document.querySelector('.form button').textContent = 'Update Note';
            document.querySelector('.form button').onclick = updateNote;
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
        
        async function updateNote() {
            const title = document.getElementById('noteTitle').value.trim();
            const content = document.getElementById('noteContent').value.trim();
            
            if (!title || !content) {
                alert('Please fill in both title and content');
                return;
            }
            
            const res = await fetch(`/api/notes/${editingId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, content })
            });
            
            if (res.ok) {
                document.getElementById('noteTitle').value = '';
                document.getElementById('noteContent').value = '';
                editingId = null;
                document.querySelector('.form button').textContent = 'Create Note';
                document.querySelector('.form button').onclick = createNote;
                loadNotes();
            }
        }
        
        async function deleteNote(id) {
            if (!confirm('Delete this note?')) return;
            
            const res = await fetch(`/api/notes/${id}`, {
                method: 'DELETE'
            });
            
            if (res.ok) {
                loadNotes();
            }
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        loadNotes();
    </script>
</body>
</html>
    '''
    return html

@app.route('/api/notes', methods=['GET'])
def get_notes():
    """Get all notes"""
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM notes ORDER BY updated_at DESC')
    notes = [dict(row) for row in c.fetchall()]
    conn.close()
    return jsonify(notes)

@app.route('/api/notes', methods=['POST'])
def create_note():
    """Create a new note"""
    data = request.json
    if not data or 'title' not in data or 'content' not in data:
        return jsonify({'error': 'Title and content required'}), 400
    
    conn = get_db()
    c = conn.cursor()
    c.execute(
        'INSERT INTO notes (title, content, updated_at) VALUES (?, ?, ?)',
        (data['title'], data['content'], datetime.now().isoformat())
    )
    note_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'id': note_id, 'message': 'Note created'}), 201

@app.route('/api/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    """Get a single note"""
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
    note = c.fetchone()
    conn.close()
    
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    
    return jsonify(dict(note))

@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    """Update a note"""
    data = request.json
    if not data or 'title' not in data or 'content' not in data:
        return jsonify({'error': 'Title and content required'}), 400
    
    conn = get_db()
    c = conn.cursor()
    c.execute(
        'UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?',
        (data['title'], data['content'], datetime.now().isoformat(), note_id)
    )
    conn.commit()
    conn.close()
    
    if c.rowcount == 0:
        return jsonify({'error': 'Note not found'}), 404
    
    return jsonify({'message': 'Note updated'})

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """Delete a note"""
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM notes WHERE id = ?', (note_id,))
    conn.commit()
    conn.close()
    
    if c.rowcount == 0:
        return jsonify({'error': 'Note not found'}), 404
    
    return jsonify({'message': 'Note deleted'})

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
