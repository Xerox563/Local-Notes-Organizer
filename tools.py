import json
import requests
from pathlib import Path
from datetime import datetime

class NoteManager:
    """Manages local note storage."""
    
    def __init__(self, base_path: str = "notes"):
        # Create notes folder if it doesn't exist
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
    
    def create(self, title: str, content: str) -> str:
        """Create a new note. Returns note_id."""
        
        # Check if title and content are not empty
        if not title.strip() or not content.strip():
            raise ValueError("Title and content required")
        
        # Convert title to safe filename (lowercase, spaces to underscores)
        note_id = title.lower().replace(" ", "_")
        note_path = self.base_path / f"{note_id}.txt"
        
        # Prevent creating duplicate notes
        if note_path.exists():
            raise ValueError(f"Note '{note_id}' exists")
        
        # Create JSON object with note data and timestamp
        data = {
            "title": title,
            "content": content,
            "created_at": datetime.now().isoformat()
        }
        
        # Write JSON to file
        with open(note_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Return the note_id
        return note_id
    
    def read(self, note_id: str) -> dict:
        """Read a note by note_id. Returns note data."""
        
        # Build full file path from note_id
        note_path = self.base_path / f"{note_id}.txt"
        
        # Check if note file exists, raise error if not
        if not note_path.exists():
            raise FileNotFoundError(f"Note '{note_id}' not found")
        
        # Read JSON file and return the data
        with open(note_path, 'r') as f:
            data = json.load(f)
        
        return data
    
    def search(self, query: str) -> list:
        """Search all notes for a keyword. Returns list of matching notes."""
        
        # Check if query is not empty
        if not query.strip():
            raise ValueError("Search query required")
        
        # Make query lowercase for case-insensitive search
        query_lower = query.lower()
        
        # List to store all matching notes
        results = []
        
        # Loop through all .txt files in notes folder
        for note_path in self.base_path.glob("*.txt"):
            try:
                # Read the JSON file
                with open(note_path, 'r') as f:
                    data = json.load(f)
                
                # Get title and content
                title = data.get("title", "").lower()
                content = data.get("content", "").lower()
                
                # Check if query appears in title or content
                if query_lower in title or query_lower in content:
                    # Extract filename without .txt extension
                    note_id = note_path.stem
                    
                    # Add to results list
                    results.append({
                        "note_id": note_id,
                        "title": data.get("title"),
                        "preview": data.get("content")[:100] + "..."
                    })
            
            except json.JSONDecodeError:
                # Skip corrupted files
                continue
        
        # Return all matching notes
        return results
    
    def update(self, note_id: str, content: str) -> dict:
        """Update a note's content. Returns updated note data."""
        
        # Check if content is not empty
        if not content.strip():
            raise ValueError("Content required")
        
        # Build full file path from note_id
        note_path = self.base_path / f"{note_id}.txt"
        
        # Check if note file exists, raise error if not
        if not note_path.exists():
            raise FileNotFoundError(f"Note '{note_id}' not found")
        
        # Read existing note data
        with open(note_path, 'r') as f:
            data = json.load(f)
        
        # Update only the content, keep title and created_at same
        data["content"] = content
        
        # Add updated_at timestamp
        data["updated_at"] = datetime.now().isoformat()
        
        # Write updated data back to file
        with open(note_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Return the updated note data
        return data


class SummarizeNote:
    """Handle summarization using OpenRouter API."""
    
    def __init__(self, api_key: str):
        # Store API key from environment
        self.api_key = api_key
        # OpenRouter API endpoint
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
    
    def summarize(self, content: str) -> str:
        """Summarize note content using OpenRouter API. Returns summary text."""
        
        # Check if content is not empty
        if not content.strip():
            raise ValueError("Content required")
        
        # Build request headers with API key
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Build request body with prompt
        payload = {
            "model": "meta-llama/llama-2-7b-chat",
            "messages": [
                {
                    "role": "user",
                    "content": f"Summarize this in 50 words:\n\n{content}"
                }
            ]
        }
        
        try:
            # Send POST request to OpenRouter API
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=10)
            
            # Raise error if request failed
            response.raise_for_status()
            
            # Parse JSON response
            data = response.json()
            
            # Extract summary from response
            summary = data["choices"][0]["message"]["content"]
            
            # Return the summary
            return summary
        
        except requests.exceptions.Timeout:
            # If request takes too long, return error
            raise Exception("API request timeout")
        except requests.exceptions.HTTPError as e:
            # If API returns error status code
            raise Exception(f"API error: {e.response.status_code}")
        except KeyError:
            # If response format is unexpected
            raise Exception("Invalid API response format")
        except Exception as e:
            # Any other error
            raise Exception(f"Summarize failed: {str(e)}")
