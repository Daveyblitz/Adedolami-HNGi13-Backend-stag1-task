import pytest
from app import app, string_storage, compute_string_properties
import json


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
    # Clear storage after each test
    string_storage.clear()


def test_compute_string_properties():
    """Test the string property computation function."""
    result = compute_string_properties("racecar")
    
    assert result['length'] == 7
    assert result['is_palindrome'] == True
    assert result['word_count'] == 1
    assert result['unique_characters'] == 4  # r, a, c, e
    assert 'sha256_hash' in result
    assert result['character_frequency_map']['r'] == 2
    assert result['character_frequency_map']['a'] == 2


def test_create_string_success(client):
    """Test successful string creation."""
    response = client.post('/strings',
                          json={'value': 'hello world'},
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['value'] == 'hello world'
    assert data['properties']['length'] == 11
    assert data['properties']['word_count'] == 2
    assert 'id' in data
    assert 'created_at' in data


def test_create_string_duplicate(client):
    """Test duplicate string creation returns 409."""
    client.post('/strings', json={'value': 'test'})
    response = client.post('/strings', json={'value': 'test'})
    
    assert response.status_code == 409


def test_create_string_missing_value(client):
    """Test missing value field returns 400."""
    response = client.post('/strings', json={})
    assert response.status_code == 400


def test_create_string_invalid_type(client):
    """Test invalid data type returns 422."""
    response = client.post('/strings', json={'value': 123})
    assert response.status_code == 422


def test_get_string_success(client):
    """Test successful string retrieval."""
    client.post('/strings', json={'value': 'test string'})
    response = client.get('/strings/test string')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['value'] == 'test string'


def test_get_string_not_found(client):
    """Test getting non-existent string returns 404."""
    response = client.get('/strings/nonexistent')
    assert response.status_code == 404


def test_get_all_strings(client):
    """Test getting all strings."""
    client.post('/strings', json={'value': 'first'})
    client.post('/strings', json={'value': 'second'})
    
    response = client.get('/strings')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['count'] == 2
    assert len(data['data']) == 2


def test_filter_by_palindrome(client):
    """Test filtering by palindrome."""
    client.post('/strings', json={'value': 'racecar'})
    client.post('/strings', json={'value': 'hello'})
    
    response = client.get('/strings?is_palindrome=true')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['data'][0]['value'] == 'racecar'


def test_filter_by_length(client):
    """Test filtering by min and max length."""
    client.post('/strings', json={'value': 'hi'})
    client.post('/strings', json={'value': 'hello'})
    client.post('/strings', json={'value': 'hello world'})
    
    response = client.get('/strings?min_length=3&max_length=6')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['data'][0]['value'] == 'hello'


def test_filter_by_word_count(client):
    """Test filtering by word count."""
    client.post('/strings', json={'value': 'one'})
    client.post('/strings', json={'value': 'one two'})
    client.post('/strings', json={'value': 'one two three'})
    
    response = client.get('/strings?word_count=2')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['data'][0]['value'] == 'one two'


def test_filter_by_contains_character(client):
    """Test filtering by contains character."""
    client.post('/strings', json={'value': 'hello'})
    client.post('/strings', json={'value': 'world'})
    
    response = client.get('/strings?contains_character=h')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['data'][0]['value'] == 'hello'


def test_natural_language_single_word_palindrome(client):
    """Test natural language query for single word palindromes."""
    client.post('/strings', json={'value': 'racecar'})
    client.post('/strings', json={'value': 'hello world'})
    
    response = client.get('/strings/filter-by-natural-language?query=all single word palindromic strings')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['interpreted_query']['parsed_filters']['word_count'] == 1
    assert data['interpreted_query']['parsed_filters']['is_palindrome'] == True


def test_natural_language_longer_than(client):
    """Test natural language query for strings longer than X characters."""
    client.post('/strings', json={'value': 'hi'})
    client.post('/strings', json={'value': 'hello world'})
    
    response = client.get('/strings/filter-by-natural-language?query=strings longer than 5 characters')
    data = json.loads(response.data)
    
    assert data['count'] == 1
    assert data['data'][0]['value'] == 'hello world'


def test_delete_string_success(client):
    """Test successful string deletion."""
    client.post('/strings', json={'value': 'to delete'})
    response = client.delete('/strings/to delete')
    
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = client.get('/strings/to delete')
    assert get_response.status_code == 404


def test_delete_string_not_found(client):
    """Test deleting non-existent string returns 404."""
    response = client.delete('/strings/nonexistent')
    assert response.status_code == 404


def test_home_endpoint(client):
    """Test the home/health check endpoint."""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'message' in data
    assert 'endpoints' in data
