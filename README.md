# Notes API

Simple REST API for managing notes with a beautiful web interface. Full CRUD operations (Create, Read, Update, Delete).

## Features

- ✅ RESTful API endpoints
- ✅ Web interface (HTML/CSS/JS)
- ✅ SQLite database
- ✅ Create, read, update, delete notes
- ✅ Beautiful, responsive UI
- ✅ CORS enabled for API access

## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python app.py

# Open http://localhost:5000 in your browser
```

### API Endpoints

**GET `/api/notes`** - Get all notes
```bash
curl http://localhost:5000/api/notes
```

**POST `/api/notes`** - Create a note
```bash
curl -X POST http://localhost:5000/api/notes \
  -H "Content-Type: application/json" \
  -d '{"title": "My Note", "content": "Note content here"}'
```

**GET `/api/notes/:id`** - Get a single note
```bash
curl http://localhost:5000/api/notes/1
```

**PUT `/api/notes/:id`** - Update a note
```bash
curl -X PUT http://localhost:5000/api/notes/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "content": "Updated content"}'
```

**DELETE `/api/notes/:id`** - Delete a note
```bash
curl -X DELETE http://localhost:5000/api/notes/1
```

## Deployment

### Railway

1. Connect your GitHub repo to Railway
2. Railway will auto-detect Python
3. Set start command: `python app.py`
4. Deploy!

### Render

1. Connect GitHub repo
2. Build command: `pip install -r requirements.txt`
3. Start command: `python app.py`
4. Deploy!

### Vercel

Create `vercel.json`:
```json
{
  "version": 2,
  "builds": [{"src": "app.py", "use": "@vercel/python"}],
  "routes": [{"src": "/(.*)", "dest": "app.py"}]
}
```

## Project Structure

```
notes-api/
├── app.py              # Flask application (API + web interface)
├── requirements.txt    # Python dependencies
├── .gitignore         # Git ignore rules
├── README.md          # This file
└── notes.db           # SQLite database (created automatically)
```

## Tech Stack

- **Backend:** Flask (Python)
- **Database:** SQLite
- **Frontend:** Vanilla HTML/CSS/JavaScript
- **CORS:** flask-cors

## License

MIT
