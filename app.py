from flask import Flask, request, jsonify
from datetime import datetime, timezone
import hashlib
import re

app = Flask(__name__)

# In-memory storage for analyzed strings
# Key: string_value, Value: complete string data
string_storage = {}


def compute_string_properties(value):
    """
    Compute all properties for a given string.
    
    Args:
        value (str): The string to analyze
        
    Returns:
        dict: Dictionary containing all computed properties
    """
    # 1. Length
    length = len(value)
    
    # 2. Is palindrome (case-insensitive)
    normalized = value.lower()
    is_palindrome = normalized == normalized[::-1]
    
    # 3. Unique characters
    unique_characters = len(set(value))
    
    # 4. Word count (split by whitespace)
    word_count = len(value.split())
    
    # 5. SHA-256 hash
    sha256_hash = hashlib.sha256(value.encode('utf-8')).hexdigest()
    
    # 6. Character frequency map
    character_frequency_map = {}
    for char in value:
        character_frequency_map[char] = character_frequency_map.get(char, 0) + 1
    
    return {
        "length": length,
        "is_palindrome": is_palindrome,
        "unique_characters": unique_characters,
        "word_count": word_count,
        "sha256_hash": sha256_hash,
        "character_frequency_map": character_frequency_map
    }


@app.route('/strings', methods=['POST'])
def create_string():
    """
    POST /strings - Analyze and store a string
    
    Returns:
        201: String analyzed and stored successfully
        400: Bad request (missing value field)
        409: String already exists
        422: Invalid data type for value
    """
    try:
        data = request.get_json()
        
        # Validate request body
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        if 'value' not in data:
            return jsonify({"error": "Missing 'value' field in request body"}), 400
        
        value = data['value']
        
        # Check if value is a string
        if not isinstance(value, str):
            return jsonify({"error": "Invalid data type for 'value'. Must be a string"}), 422
        
        # Check if string already exists
        if value in string_storage:
            return jsonify({"error": "String already exists in the system"}), 409
        
        # Compute properties
        properties = compute_string_properties(value)
        
        # Create timestamp
        created_at = datetime.now(timezone.utc).isoformat()
        
        # Store the string data
        string_data = {
            "id": properties["sha256_hash"],
            "value": value,
            "properties": properties,
            "created_at": created_at
        }
        
        string_storage[value] = string_data
        
        return jsonify(string_data), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/strings/<path:string_value>', methods=['GET'])
def get_string(string_value):
    """
    GET /strings/{string_value} - Retrieve a specific string
    
    Returns:
        200: String found
        404: String not found
    """
    if string_value not in string_storage:
        return jsonify({"error": "String does not exist in the system"}), 404

    requested_string = string_storage[string_value]

    return jsonify(
        {
  "id": requested_string["id"],
  "value": requested_string["value"],
  "properties": requested_string["properties"],
  "created_at": requested_string["created_at"]
}
    ), 200

     
@app.route('/strings', methods=['GET'])
def get_all_strings():
    """
    GET /strings - Get all strings with optional filtering
    
    Query Parameters:
        - is_palindrome: boolean (true/false)
        - min_length: integer (minimum string length)
        - max_length: integer (maximum string length)
        - word_count: integer (exact word count)
        - contains_character: string (single character to search for)
    
    Returns:
        200: List of strings matching filters
        400: Invalid query parameters
    """
    try:
        # Extract query parameters
        filters_applied = {}
        
        is_palindrome_param = request.args.get('is_palindrome')
        min_length_param = request.args.get('min_length')
        max_length_param = request.args.get('max_length')
        word_count_param = request.args.get('word_count')
        contains_character_param = request.args.get('contains_character')
        
        # Parse and validate parameters
        is_palindrome_filter = None
        if is_palindrome_param is not None:
            if is_palindrome_param.lower() == 'true':
                is_palindrome_filter = True
                filters_applied['is_palindrome'] = True
            elif is_palindrome_param.lower() == 'false':
                is_palindrome_filter = False
                filters_applied['is_palindrome'] = False
            else:
                return jsonify({"error": "Invalid value for 'is_palindrome'. Must be 'true' or 'false'"}), 400
        
        min_length_filter = None
        if min_length_param is not None:
            try:
                min_length_filter = int(min_length_param)
                filters_applied['min_length'] = min_length_filter
            except ValueError:
                return jsonify({"error": "Invalid value for 'min_length'. Must be an integer"}), 400
        
        max_length_filter = None
        if max_length_param is not None:
            try:
                max_length_filter = int(max_length_param)
                filters_applied['max_length'] = max_length_filter
            except ValueError:
                return jsonify({"error": "Invalid value for 'max_length'. Must be an integer"}), 400
        
        word_count_filter = None
        if word_count_param is not None:
            try:
                word_count_filter = int(word_count_param)
                filters_applied['word_count'] = word_count_filter
            except ValueError:
                return jsonify({"error": "Invalid value for 'word_count'. Must be an integer"}), 400
        
        contains_character_filter = None
        if contains_character_param is not None:
            if len(contains_character_param) != 1:
                return jsonify({"error": "Invalid value for 'contains_character'. Must be a single character"}), 400
            contains_character_filter = contains_character_param
            filters_applied['contains_character'] = contains_character_filter
        
        # Apply filters
        filtered_data = []
        for string_data in string_storage.values():
            properties = string_data['properties']
            
            # Check each filter
            if is_palindrome_filter is not None and properties['is_palindrome'] != is_palindrome_filter:
                continue
            
            if min_length_filter is not None and properties['length'] < min_length_filter:
                continue
            
            if max_length_filter is not None and properties['length'] > max_length_filter:
                continue
            
            if word_count_filter is not None and properties['word_count'] != word_count_filter:
                continue
            
            if contains_character_filter is not None and contains_character_filter not in string_data['value']:
                continue
            
            filtered_data.append(string_data)
        
        response = {
            "data": filtered_data,
            "count": len(filtered_data),
            "filters_applied": filters_applied
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/strings/filter-by-natural-language', methods=['GET'])
def filter_by_natural_language():
    """
    GET /strings/filter-by-natural-language - Filter using natural language queries
    
    Query Parameter:
        - query: Natural language string describing the filter
    
    Returns:
        200: List of strings matching the interpreted query
        400: Unable to parse query
        422: Query parsed but resulted in conflicting filters
    """
    try:
        query = request.args.get('query', '')
        
        if not query:
            return jsonify({"error": "Missing 'query' parameter"}), 400
        
        # Parse the natural language query
        parsed_filters = parse_natural_language_query(query)
        
        if parsed_filters is None:
            return jsonify({"error": "Unable to parse natural language query"}), 400
        
        # Check for conflicting filters
        if 'min_length' in parsed_filters and 'max_length' in parsed_filters:
            if parsed_filters['min_length'] > parsed_filters['max_length']:
                return jsonify({"error": "Query parsed but resulted in conflicting filters: min_length > max_length"}), 422
        
        # Apply filters
        filtered_data = []
        for string_data in string_storage.values():
            properties = string_data['properties']
            
            # Check each filter
            if 'is_palindrome' in parsed_filters and properties['is_palindrome'] != parsed_filters['is_palindrome']:
                continue
            
            if 'min_length' in parsed_filters and properties['length'] < parsed_filters['min_length']:
                continue
            
            if 'max_length' in parsed_filters and properties['length'] > parsed_filters['max_length']:
                continue
            
            if 'word_count' in parsed_filters and properties['word_count'] != parsed_filters['word_count']:
                continue
            
            if 'contains_character' in parsed_filters and parsed_filters['contains_character'] not in string_data['value']:
                continue
            
            filtered_data.append(string_data)
        
        response = {
            "data": filtered_data,
            "count": len(filtered_data),
            "interpreted_query": {
                "original": query,
                "parsed_filters": parsed_filters
            }
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


def parse_natural_language_query(query):
    """
    Parse natural language query into filter parameters.
    
    Args:
        query (str): Natural language query string
        
    Returns:
        dict: Parsed filters or None if unable to parse
    """
    query_lower = query.lower()
    filters = {}
    
    # Detect palindrome
    if re.search(r'\bpalindrom(e|ic)\b', query_lower):
        filters['is_palindrome'] = True
    
    # Detect word count
    if re.search(r'\bsingle word\b', query_lower) or re.search(r'\bone word\b', query_lower):
        filters['word_count'] = 1
    elif re.search(r'\btwo word(s)?\b', query_lower):
        filters['word_count'] = 2
    elif re.search(r'\bthree word(s)?\b', query_lower):
        filters['word_count'] = 3
    
    # Detect length constraints
    # "longer than X characters" or "more than X characters"
    match = re.search(r'(?:longer|more) than (\d+) character(s)?', query_lower)
    if match:
        filters['min_length'] = int(match.group(1)) + 1
    
    # "shorter than X characters" or "less than X characters"
    match = re.search(r'(?:shorter|less) than (\d+) character(s)?', query_lower)
    if match:
        filters['max_length'] = int(match.group(1)) - 1
    
    # "at least X characters"
    match = re.search(r'at least (\d+) character(s)?', query_lower)
    if match:
        filters['min_length'] = int(match.group(1))
    
    # "at most X characters"
    match = re.search(r'at most (\d+) character(s)?', query_lower)
    if match:
        filters['max_length'] = int(match.group(1))
    
    # Detect contains_character
    # "containing the letter X" or "contain the letter X"
    match = re.search(r'contain(?:ing|s)? (?:the )?letter ([a-z])', query_lower)
    if match:
        filters['contains_character'] = match.group(1)
    
    # "first vowel" typically means 'a'
    if re.search(r'first vowel', query_lower):
        filters['contains_character'] = 'a'
    
    # If no filters were parsed, return None
    if not filters:
        return None
    
    return filters


@app.route('/strings/<path:string_value>', methods=['DELETE'])
def delete_string(string_value):
    """
    DELETE /strings/{string_value} - Delete a specific string
    
    Returns:
        204: String deleted successfully (no content)
        404: String not found
    """
    if string_value not in string_storage:
        return jsonify({"error": "String does not exist in the system"}), 404
    
    del string_storage[string_value]
    
    return '', 204


@app.route('/', methods=['GET'])
def home():
    """Health check endpoint"""
    return jsonify({
        "message": "String Analyzer Service API",
        "version": "1.0.0",
        "endpoints": [
            "POST /strings - Analyze and store a string",
            "GET /strings/{string_value} - Retrieve a specific string",
            "GET /strings - Get all strings with filtering",
            "GET /strings/filter-by-natural-language/{string_value} - Natural language filtering",
            "DELETE /strings/{string_value} - Delete a string"
        ]
    }), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
