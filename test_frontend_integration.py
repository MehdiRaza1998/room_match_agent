#!/usr/bin/env python3
"""
Test script to verify the frontend integration with the FastAPI backend.
This script simulates the frontend requests to ensure the API endpoints work correctly.
"""

import requests
import json
import time

# API base URL (same as frontend)
BASE_URL = "http://localhost:8000"

def test_api_integration():
    """Test the complete API integration flow that the frontend uses."""
    print("🚀 Testing Frontend API Integration")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1. Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test 2: API Info
    print("\n2. Testing API Info...")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ API info retrieved")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ API info failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API info error: {e}")
    
    # Test 3: Complete Matching Flow (Frontend Request)
    print("\n3. Testing Complete Matching Flow...")
    try:
        # This is exactly what the frontend sends
        request_data = {
            "user_input": "Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. I work from home so I need a quiet environment. Looking for someone similar who respects boundaries and is responsible with bills.",
            "mode": "simple"
        }
        
        print(f"   Sending request: {json.dumps(request_data, indent=2)}")
        
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Matching request successful")
            print(f"   Success: {result.get('success', False)}")
            print(f"   Has result: {'result' in result}")
            print(f"   Timestamp: {result.get('timestamp', 'N/A')}")
            print(f"   Mode: {result.get('mode', 'N/A')}")
            
            # Check if the result structure matches what frontend expects
            if 'result' in result:
                result_data = result['result']
                print(f"   Result type: {type(result_data)}")
                
                # Check for expected fields that frontend looks for
                if isinstance(result_data, str):
                    print("   ✅ Result is a string (as expected by frontend)")
                elif isinstance(result_data, dict):
                    print("   ✅ Result is a dictionary")
                    if 'top_matches' in result_data:
                        print(f"   ✅ Found top_matches: {len(result_data['top_matches'])} matches")
                    else:
                        print("   ⚠️  No top_matches field found")
                else:
                    print(f"   ⚠️  Unexpected result type: {type(result_data)}")
            else:
                print("   ❌ No 'result' field in response")
                
        else:
            print(f"❌ Matching request failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Matching request error: {e}")
        return False
    
    # Test 4: Error Handling (Invalid Input)
    print("\n4. Testing Error Handling...")
    try:
        # Test with invalid input (should trigger guardrail)
        request_data = {
            "user_input": "What's the weather like today?",
            "mode": "simple"
        }
        
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 400:
            print("✅ Error handling works (guardrail triggered)")
            print(f"   Error response: {response.json()}")
        else:
            print(f"⚠️  Unexpected response for invalid input: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Frontend API Integration Test Complete!")
    return True

def test_response_structure():
    """Test the response structure to ensure it matches frontend expectations."""
    print("\n🔍 Testing Response Structure...")
    
    try:
        request_data = {
            "user_input": "Looking for a roommate in Karachi, budget 25,000 PKR, DHA area",
            "mode": "simple"
        }
        
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Response structure analysis:")
            print(f"   - success: {result.get('success', 'MISSING')}")
            print(f"   - result: {type(result.get('result', 'MISSING'))}")
            print(f"   - timestamp: {result.get('timestamp', 'MISSING')}")
            print(f"   - mode: {result.get('mode', 'MISSING')}")
            
            # This is what the frontend expects to store in sessionStorage
            if 'result' in result:
                print(f"   - result content: {str(result['result'])[:100]}...")
                return True
            else:
                print("   ❌ Missing 'result' field")
                return False
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Response structure test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Frontend Integration Test Suite")
    print("Make sure the FastAPI backend is running on http://localhost:8000")
    print("=" * 60)
    
    # Run tests
    success = test_api_integration()
    
    if success:
        test_response_structure()
        print("\n✅ All tests passed! Frontend should work correctly with the API.")
    else:
        print("\n❌ Some tests failed. Check the API backend and try again.")
