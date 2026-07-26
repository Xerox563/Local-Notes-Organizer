# Local Notes Organizer - MCP Server

A FastAPI-based notes management system designed to work with Claude.ai via MCP (Model Context Protocol).

## Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Update .env with your OpenRouter API key
# Get free key from: https://openrouter.ai/keys
```

### 2. Run Server

```bash
uvicorn server:app --reload
```

Server starts at: `http://localhost:8000`

### 3. Verify Server

```bash
# Health check
curl http://localhost:8000/health

# See available tools
curl http://localhost:8000/tools
```

### 4. Connect to Claude.ai

**Option A: Using ngrok (Recommended)**

```bash
# Install ngrok: https://ngrok.com/download

# Expose your local server
ngrok http 8000

# Copy the URL (e.g., https://xxxx-xxx-xxx-xxx.ngrok.io)
```

Then in Claude.ai:
1. Go to Settings
2. Add custom MCP server
3. Enter URL: `https://xxxx-xxx-xxx-xxx.ngrok.io/tools`
4. Start using Claude!

**Option B: Local Testing (Without Claude.ai)**

```bash
# Test create
curl -X POST http://localhost:8000/tools/create_note \
  -H "Content-Type: application/json" \
  -d '{"title": "My Note", "content": "Hello world"}'

# Test read
curl -X POST http://localhost:8000/tools/read_note?note_id=my_note

# Test search
curl -X POST http://localhost:8000/tools/search_notes?query=hello

# Test update
curl -X POST http://localhost:8000/tools/update_note?note_id=my_note \
  -H "Content-Type: application/json" \
  -d '{"content": "Updated content"}'

# Test summarize
curl -X POST http://localhost:8000/tools/summarize_note?note_id=my_note
```

## Available Tools

### 1. Create Note
```
POST /tools/create_note
Body: {"title": "string", "content": "string"}
Returns: {success: true, note_id: "string", message: "string"}
```

### 2. Read Note
```
POST /tools/read_note?note_id=string
Returns: {success: true, note_id: "string", data: {...}}
```

### 3. Search Notes
```
POST /tools/search_notes?query=string
Returns: {success: true, query: "string", found: number, notes: [...]}
```

### 4. Update Note
```
POST /tools/update_note?note_id=string
Body: {"content": "string"}
Returns: {success: true, note_id: "string", data: {...}}
```

### 5. Summarize Note
```
POST /tools/summarize_note?note_id=string
Returns: {success: true, note_id: "string", summary: "string"}
```

## Project Structure

```
local-notes-organizer/
├── server.py           # FastAPI MCP server
├── tools.py            # Business logic (NoteManager, SummarizeNote)
├── requirements.txt    # Dependencies
├── .env                # API keys (not in git)
├── .gitignore         # Git exclusions
├── README.md          # This file
└── notes/             # Auto-created folder for note storage
```

## How It Works

1. **User** → Talks to Claude.ai
2. **Claude** → Calls your MCP tool endpoints
3. **Server** → Processes request using tools.py
4. **Storage** → Saves notes as JSON files in notes/ folder
5. **Response** → Returns to Claude
6. **User** → Receives Claude's response

## Example: Creating a Note via Claude

```
User: "Create a note about my Python project"

Claude: "I'll create that for you"
[Calls POST /tools/create_note]

Response: {
  "success": true,
  "note_id": "my_python_project",
  "message": "Note 'My Python Project' created successfully"
}

Claude: "Done! I've created a note about your Python project."
```

## Environment Variables

```
OPENROUTER_API_KEY=your_key_here      # Required for summarize feature
NOTES_FOLDER=notes                     # Where notes are stored
LOG_LEVEL=INFO                         # Logging level
```

## Troubleshooting

**Q: "Note already exists" error**
- Each title becomes unique filename (lowercase, spaces→underscores)
- Use different titles or update existing notes

**Q: "API key not configured" error**
- Add your OpenRouter key to .env file
- Get free key: https://openrouter.ai/keys

**Q: Claude can't connect to server**
- Make sure server is running: `uvicorn server:app --reload`
- Check health: `curl http://localhost:8000/health`
- Use ngrok to expose local server to internet
- Verify ngrok URL in Claude settings

**Q: Server crashes on startup**
- Check Python version (3.8+)
- Reinstall dependencies: `pip install -r requirements.txt`
- Check .env file exists

## Support

- Server logs show all errors
- Check `/tools` endpoint for available tools
- Test endpoints with curl before connecting to Claude
