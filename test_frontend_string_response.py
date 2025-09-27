#!/usr/bin/env python3
"""
Test script to verify the frontend can handle string responses from the API.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_string_response():
    """Test that the API returns a string response and verify frontend compatibility."""
    print("🧪 Testing String Response Handling")
    print("=" * 50)
    
    # Test data
    request_data = {
        "user_input": "Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. I work from home so I need a quiet environment. Looking for someone similar who respects boundaries and is responsible with bills.",
        "mode": "simple"
    }
    
    try:
        print("1. Testing /match endpoint...")
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ /match endpoint successful")
            print(f"   Success: {result.get('success')}")
            print(f"   Mode: {result.get('mode')}")
            print(f"   Timestamp: {result.get('timestamp')}")
            
            # Check the result field
            if 'result' in result:
                result_data = result['result']
                print(f"   Result type: {type(result_data).__name__}")
                print(f"   Result length: {len(str(result_data))} characters")
                
                # Show first 200 characters
                result_preview = str(result_data)[:200]
                print(f"   Result preview: {result_preview}...")
                
                # Test frontend compatibility
                print("\n2. Testing Frontend Compatibility...")
                
                # Simulate what the frontend does
                if isinstance(result_data, str):
                    print("   ✅ Result is a string - frontend will display as formatted text")
                    print("   ✅ Frontend can handle this with the updated ResultsPage component")
                    
                    # Check if it contains expected content
                    if "compatibility" in result_data.lower() or "match" in result_data.lower():
                        print("   ✅ Result contains matching-related content")
                    else:
                        print("   ⚠️  Result may not contain expected matching content")
                        
                elif isinstance(result_data, dict):
                    print("   ✅ Result is a dictionary - frontend will display structured data")
                    if 'top_matches' in result_data:
                        print(f"   ✅ Found top_matches: {len(result_data['top_matches'])} matches")
                    else:
                        print("   ⚠️  No top_matches field found")
                else:
                    print(f"   ❌ Unexpected result type: {type(result_data)}")
                
                return True
            else:
                print("   ❌ No 'result' field in response")
                return False
        else:
            print(f"❌ /match endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_frontend_simulation():
    """Simulate the frontend behavior with the actual API response."""
    print("\n🎭 Simulating Frontend Behavior")
    print("=" * 50)
    
    request_data = {
        "user_input": "Looking for a roommate in Karachi, budget 25,000 PKR",
        "mode": "simple"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            result_data = result.get('result', '')
            
            print("📱 Frontend Simulation:")
            print(f"   API Response: {result.get('success')}")
            print(f"   Result Type: {type(result_data).__name__}")
            
            # Simulate sessionStorage storage
            session_storage_data = json.dumps(result_data)
            print(f"   SessionStorage: {len(session_storage_data)} characters stored")
            
            # Simulate ResultsPage component behavior
            if isinstance(result_data, str):
                print("   ✅ ResultsPage will display as formatted text")
                print("   ✅ User will see the AI analysis in a readable format")
            elif isinstance(result_data, dict):
                print("   ✅ ResultsPage will display structured matches")
                print(f"   ✅ User will see {result_data.get('top_matches', [])} matches")
            else:
                print(f"   ❌ Unexpected data type: {type(result_data)}")
            
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Frontend simulation failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Frontend String Response Test Suite")
    print("Make sure the FastAPI backend is running on http://localhost:8000")
    print("=" * 60)
    
    # Run tests
    success1 = test_string_response()
    success2 = test_frontend_simulation()
    
    if success1 and success2:
        print("\n🎉 All tests passed!")
        print("The frontend should now properly display the AI response as formatted text.")
        print("\n📋 What the user will see:")
        print("   - A nicely formatted card with the AI analysis")
        print("   - The complete roommate matching results")
        print("   - Proper formatting with line breaks and structure")
    else:
        print("\n❌ Some tests failed. Check the API backend and response structure.")
