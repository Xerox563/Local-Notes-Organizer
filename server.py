import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from tools import NoteManager, SummarizeNote

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI()

# Initialize NoteManager
manager = NoteManager()

# Get API key from environment
api_key = os.getenv("OPENROUTER_API_KEY")

# Define request schemas
class NoteCreate(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    content: str

# ============================================================================
# MCP TOOL ENDPOINTS
# ============================================================================

@app.post("/tools/create_note")
def tool_create_note(data: NoteCreate):
    """MCP Tool: Create a new note."""
    try:
        # Call manager.create()
        note_id = manager.create(data.title, data.content)
        
        # Return MCP tool result format
        return {
            "success": True,
            "note_id": note_id,
            "message": f"Note '{data.title}' created successfully"
        }
    except ValueError as e:
        # Return error in MCP format
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/tools/read_note")
def tool_read_note(note_id: str):
    """MCP Tool: Read a note by note_id."""
    try:
        # Call manager.read()
        note_data = manager.read(note_id)
        
        # Return MCP tool result
        return {
            "success": True,
            "note_id": note_id,
            "data": note_data
        }
    except FileNotFoundError as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/tools/search_notes")
def tool_search_notes(query: str):
    """MCP Tool: Search all notes for a keyword."""
    try:
        # Call manager.search()
        results = manager.search(query)
        
        # Return MCP tool result
        return {
            "success": True,
            "query": query,
            "found": len(results),
            "notes": results
        }
    except ValueError as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/tools/update_note")
def tool_update_note(note_id: str, data: NoteUpdate):
    """MCP Tool: Update a note's content."""
    try:
        # Call manager.update()
        updated_data = manager.update(note_id, data.content)
        
        # Return MCP tool result
        return {
            "success": True,
            "note_id": note_id,
            "message": f"Note updated successfully",
            "data": updated_data
        }
    except FileNotFoundError as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }
    except ValueError as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/tools/summarize_note")
def tool_summarize_note(note_id: str):
    """MCP Tool: Summarize a note using OpenRouter API."""
    try:
        # Check if API key exists
        if not api_key:
            return {
                "success": False,
                "error": "OpenRouter API key not configured"
            }
        
        # Call manager.read() to get note content
        note_data = manager.read(note_id)
        content = note_data.get("content")
        
        # Initialize summarizer with API key
        summarizer = SummarizeNote(api_key)
        
        # Call API to summarize
        summary = summarizer.summarize(content)
        
        # Return MCP tool result
        return {
            "success": True,
            "note_id": note_id,
            "summary": summary
        }
    
    except FileNotFoundError as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }
    except Exception as e:
        # Return error
        return {
            "success": False,
            "error": str(e)
        }

# ============================================================================
# INFO ENDPOINT
# ============================================================================

@app.get("/tools")
def get_tools():
    """Return all available tools."""
    return {
        "tools": [
            {
                "name": "create_note",
                "description": "Create a new note",
                "endpoint": "POST /tools/create_note",
                "parameters": {
                    "title": "string - Note title",
                    "content": "string - Note content"
                }
            },
            {
                "name": "read_note",
                "description": "Read a note by note_id",
                "endpoint": "POST /tools/read_note",
                "parameters": {
                    "note_id": "string - The note identifier"
                }
            },
            {
                "name": "search_notes",
                "description": "Search all notes for a keyword",
                "endpoint": "POST /tools/search_notes",
                "parameters": {
                    "query": "string - Search keyword"
                }
            },
            {
                "name": "update_note",
                "description": "Update a note's content",
                "endpoint": "POST /tools/update_note",
                "parameters": {
                    "note_id": "string - The note identifier",
                    "content": "string - New content"
                }
            },
            {
                "name": "summarize_note",
                "description": "Summarize a note using AI",
                "endpoint": "POST /tools/summarize_note",
                "parameters": {
                    "note_id": "string - The note identifier"
                }
            }
        ]
    }

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "online", "service": "notes-organizer"}
