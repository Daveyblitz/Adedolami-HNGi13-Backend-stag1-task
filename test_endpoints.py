"""
Quick test script to verify all endpoints are working correctly.
Run this after starting your Flask server.
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def print_response(title, response):
    """Helper function to print formatted responses."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def test_api():
    """Test all API endpoints."""
    
    print("\n🚀 Starting API Tests...\n")
    
    # Test 1: Create a palindrome string
    print("\n1️⃣  Testing POST /strings (palindrome)")
    response = requests.post(
        f"{BASE_URL}/strings",
        json={"value": "racecar"},
        headers={"Content-Type": "application/json"}
    )
    print_response("Create palindrome 'racecar'", response)
    
    # Test 2: Create a multi-word string
    print("\n2️⃣  Testing POST /strings (multi-word)")
    response = requests.post(
        f"{BASE_URL}/strings",
        json={"value": "hello world"},
        headers={"Content-Type": "application/json"}
    )
    print_response("Create 'hello world'", response)
    
    # Test 3: Try to create duplicate (should fail with 409)
    print("\n3️⃣  Testing POST /strings (duplicate - should fail)")
    response = requests.post(
        f"{BASE_URL}/strings",
        json={"value": "racecar"},
        headers={"Content-Type": "application/json"}
    )
    print_response("Duplicate 'racecar' (Expected 409)", response)
    
    # Test 4: Create more strings for filtering tests
    print("\n4️⃣  Creating more test strings...")
    test_strings = ["madam", "python", "a man a plan a canal panama", "hello"]
    for s in test_strings:
        response = requests.post(
            f"{BASE_URL}/strings",
            json={"value": s},
            headers={"Content-Type": "application/json"}
        )
        print(f"   ✓ Created: {s} (Status: {response.status_code})")
    
    # Test 5: Get specific string
    print("\n5️⃣  Testing GET /strings/{string_value}")
    response = requests.get(f"{BASE_URL}/strings/racecar")
    print_response("Get 'racecar'", response)
    
    # Test 6: Get all strings
    print("\n6️⃣  Testing GET /strings (all)")
    response = requests.get(f"{BASE_URL}/strings")
    print_response("Get all strings", response)
    
    # Test 7: Filter by palindrome
    print("\n7️⃣  Testing GET /strings?is_palindrome=true")
    response = requests.get(f"{BASE_URL}/strings?is_palindrome=true")
    print_response("Filter palindromes", response)
    
    # Test 8: Filter by word count
    print("\n8️⃣  Testing GET /strings?word_count=1")
    response = requests.get(f"{BASE_URL}/strings?word_count=1")
    print_response("Filter single-word strings", response)
    
    # Test 9: Filter by length
    print("\n9️⃣  Testing GET /strings?min_length=5&max_length=10")
    response = requests.get(f"{BASE_URL}/strings?min_length=5&max_length=10")
    print_response("Filter by length (5-10)", response)
    
    # Test 10: Filter by contains character
    print("\n🔟 Testing GET /strings?contains_character=m")
    response = requests.get(f"{BASE_URL}/strings?contains_character=m")
    print_response("Filter strings containing 'm'", response)
    
    # Test 11: Natural language query
    print("\n1️⃣1️⃣  Testing Natural Language: 'all single word palindromic strings'")
    response = requests.get(
        f"{BASE_URL}/strings/filter-by-natural-language",
        params={"query": "all single word palindromic strings"}
    )
    print_response("Natural language filter", response)
    
    # Test 12: Natural language query - longer than
    print("\n1️⃣2️⃣  Testing Natural Language: 'strings longer than 10 characters'")
    response = requests.get(
        f"{BASE_URL}/strings/filter-by-natural-language",
        params={"query": "strings longer than 10 characters"}
    )
    print_response("Natural language filter (longer than 10)", response)
    
    # Test 13: Delete a string
    print("\n1️⃣3️⃣  Testing DELETE /strings/hello")
    response = requests.delete(f"{BASE_URL}/strings/hello")
    print_response("Delete 'hello'", response)
    
    # Test 14: Verify deletion
    print("\n1️⃣4️⃣  Testing GET /strings/hello (should be 404)")
    response = requests.get(f"{BASE_URL}/strings/hello")
    print_response("Get deleted string (Expected 404)", response)
    
    # Test 15: Error handling - invalid type
    print("\n1️⃣5️⃣  Testing POST with invalid type (should be 422)")
    response = requests.post(
        f"{BASE_URL}/strings",
        json={"value": 12345},
        headers={"Content-Type": "application/json"}
    )
    print_response("Invalid type (Expected 422)", response)
    
    # Test 16: Error handling - missing value
    print("\n1️⃣6️⃣  Testing POST with missing value (should be 400)")
    response = requests.post(
        f"{BASE_URL}/strings",
        json={},
        headers={"Content-Type": "application/json"}
    )
    print_response("Missing value (Expected 400)", response)
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to the server!")
        print("Make sure your Flask server is running at http://localhost:5000")
        print("Run: python app.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
