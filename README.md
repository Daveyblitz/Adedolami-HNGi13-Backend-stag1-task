# String Analyzer Service - HNG Backend Stage 1

A RESTful API service that analyzes strings and computes their properties including length, palindrome detection, character frequency, and more.

## Features

- ✅ Analyze strings and compute multiple properties
- ✅ Store analyzed strings in memory
- ✅ Filter strings by various criteria
- ✅ Natural language query support
- ✅ Full CRUD operations
- ✅ SHA-256 hash generation for unique identification

## API Endpoints

### 1. Create/Analyze String
**POST** `/strings`

Analyzes a string and stores its computed properties.

**Request Body:**
```json
{
  "value": "string to analyze"
}
```

**Success Response (201 Created):**
```json
{
  "id": "sha256_hash_value",
  "value": "string to analyze",
  "properties": {
    "length": 17,
    "is_palindrome": false,
    "unique_characters": 12,
    "word_count": 3,
    "sha256_hash": "abc123...",
    "character_frequency_map": {
      "s": 2,
      "t": 3,
      "r": 2
    }
  },
  "created_at": "2025-08-27T10:00:00Z"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid request body or missing "value" field
- `409 Conflict`: String already exists in the system
- `422 Unprocessable Entity`: Invalid data type for "value" (must be string)

### 2. Get Specific String
**GET** `/strings/{string_value}`

Retrieves a previously analyzed string by its value.

**Success Response (200 OK):**
```json
{
  "id": "sha256_hash_value",
  "value": "requested string",
  "properties": { /* properties object */ },
  "created_at": "2025-08-27T10:00:00Z"
}
```

**Error Response:**
- `404 Not Found`: String does not exist in the system

### 3. Get All Strings with Filtering
**GET** `/strings`

Retrieves all strings with optional filtering.

**Query Parameters:**
- `is_palindrome`: boolean (true/false)
- `min_length`: integer (minimum string length)
- `max_length`: integer (maximum string length)
- `word_count`: integer (exact word count)
- `contains_character`: string (single character to search for)

**Example:**
```
GET /strings?is_palindrome=true&min_length=5&max_length=20&word_count=2&contains_character=a
```

**Success Response (200 OK):**
```json
{
  "data": [ /* array of string objects */ ],
  "count": 15,
  "filters_applied": {
    "is_palindrome": true,
    "min_length": 5,
    "max_length": 20,
    "word_count": 2,
    "contains_character": "a"
  }
}
```

### 4. Natural Language Filtering
**GET** `/strings/filter-by-natural-language?query=<natural_language_query>`

Filter strings using natural language queries.

**Example Queries:**
- "all single word palindromic strings"
- "strings longer than 10 characters"
- "palindromic strings that contain the first vowel"
- "strings containing the letter z"

**Success Response (200 OK):**
```json
{
  "data": [ /* matching strings */ ],
  "count": 3,
  "interpreted_query": {
    "original": "all single word palindromic strings",
    "parsed_filters": {
      "word_count": 1,
      "is_palindrome": true
    }
  }
}
```

### 5. Delete String
**DELETE** `/strings/{string_value}`

Deletes a string from the system.

**Success Response:**
- `204 No Content`: String deleted successfully

**Error Response:**
- `404 Not Found`: String does not exist in the system

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd backend-stage-1-task
```

2. **Create a virtual environment:**
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

### Running Locally

1. **Start the Flask development server:**
```bash
python app.py
```

The API will be available at `http://localhost:5000`

2. **Test the API:**

You can use curl, Postman, or any HTTP client to test the endpoints.

**Example with curl:**
```bash
# Create a string
curl -X POST http://localhost:5000/strings \
  -H "Content-Type: application/json" \
  -d '{"value": "racecar"}'

# Get a specific string
curl http://localhost:5000/strings/racecar

# Get all strings
curl http://localhost:5000/strings

# Filter strings
curl "http://localhost:5000/strings?is_palindrome=true&word_count=1"

# Natural language query
curl "http://localhost:5000/strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings"

# Delete a string
curl -X DELETE http://localhost:5000/strings/racecar
```

## Dependencies

- **Flask (3.0.0)**: Web framework for building the REST API
- **gunicorn (21.2.0)**: WSGI HTTP server for production deployment

## Environment Variables

No environment variables are required for basic functionality. The application uses in-memory storage.

For production deployment, you may want to set:
- `PORT`: The port number (default: 5000)
- `FLASK_ENV`: Set to "production" for production deployment

## Deployment

### Option 1: Railway

1. Install Railway CLI:
```bash
npm i -g @railway/cli
```

2. Login and initialize:
```bash
railway login
railway init
```

3. Deploy:
```bash
railway up
```

### Option 2: Heroku

1. Create a `Procfile`:
```
web: gunicorn app:app
```

2. Deploy:
```bash
heroku login
heroku create your-app-name
git push heroku main
```

### Option 3: AWS Elastic Beanstalk

1. Install EB CLI
2. Initialize and create application:
```bash
eb init -p python-3.8 string-analyzer
eb create string-analyzer-env
eb open
```

## Project Structure

```
backend-stage-1-task/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── .gitignore         # Git ignore file
├── README.md          # This file
└── Procfile           # For Heroku deployment (optional)
```

## API Documentation

Full API documentation is available in this README. The root endpoint (`/`) provides a quick reference to all available endpoints.

## Testing

You can create a test script or use Postman to test all endpoints. Here's a sample test flow:

1. POST a palindrome string
2. POST a non-palindrome string
3. GET all strings
4. GET with filters
5. GET with natural language query
6. DELETE a string
7. Verify deletion with GET

## Notes

- This implementation uses in-memory storage, so data will be lost when the server restarts
- For production use, consider integrating a database (PostgreSQL, MongoDB, etc.)
- The natural language parser supports common patterns but may not handle all possible queries
- All timestamps are in UTC timezone
- String values are case-sensitive for storage and retrieval

## License

This project is created for the HNG Backend Stage 1 task.
