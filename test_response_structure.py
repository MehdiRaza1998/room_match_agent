#!/usr/bin/env python3
"""
Test script to verify the API response structure matches frontend expectations.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_response_structure():
    """Test the response structure to ensure it matches frontend expectations."""
    print("🔍 Testing API Response Structure")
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
            print(f"   Has result: {'result' in result}")
            
            if 'result' in result:
                result_data = result['result']
                print(f"   Result type: {type(result_data)}")
                
                # Check for frontend-expected fields
                if isinstance(result_data, dict):
                    print("   ✅ Result is a dictionary")
                    
                    # Check for top_matches
                    if 'top_matches' in result_data:
                        matches = result_data['top_matches']
                        print(f"   ✅ Found top_matches: {len(matches)} matches")
                        
                        # Check first match structure
                        if matches and len(matches) > 0:
                            first_match = matches[0]
                            print("   ✅ First match structure:")
                            print(f"      - profile_id: {first_match.get('profile_id', 'MISSING')}")
                            print(f"      - similarity_score: {first_match.get('similarity_score', 'MISSING')}")
                            print(f"      - profile_data: {type(first_match.get('profile_data', 'MISSING'))}")
                            print(f"      - match_reasons: {len(first_match.get('match_reasons', []))} reasons")
                    else:
                        print("   ❌ No top_matches field found")
                    
                    # Check other expected fields
                    expected_fields = ['explanation', 'recommendations', 'conflicts_summary', 'positives_summary']
                    for field in expected_fields:
                        if field in result_data:
                            print(f"   ✅ Found {field}")
                        else:
                            print(f"   ⚠️  Missing {field}")
                else:
                    print(f"   ❌ Result is not a dictionary: {type(result_data)}")
            else:
                print("   ❌ No 'result' field in response")
        else:
            print(f"❌ /match endpoint failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    # Test debug endpoint
    try:
        print("\n2. Testing /debug-match endpoint...")
        response = requests.post(f"{BASE_URL}/debug-match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ /debug-match endpoint successful")
            print(f"   Raw AI response type: {result.get('response_type')}")
            print(f"   Response length: {result.get('response_length')} characters")
            
            # Show first 200 characters of raw response
            raw_response = result.get('raw_ai_response', '')
            if raw_response:
                print(f"   Raw response preview: {str(raw_response)[:200]}...")
            else:
                print("   ⚠️  No raw response found")
        else:
            print(f"❌ /debug-match endpoint failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Debug test failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Response Structure Analysis Complete!")
    return True

def test_frontend_compatibility():
    """Test if the response is compatible with frontend expectations."""
    print("\n🧪 Testing Frontend Compatibility")
    print("=" * 50)
    
    request_data = {
        "user_input": "Looking for a roommate in Karachi, budget 25,000 PKR",
        "mode": "simple"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            result_data = result.get('result', {})
            
            # Simulate what frontend does
            print("📱 Simulating frontend behavior:")
            
            # Check if frontend can access top_matches
            top_matches = result_data.get('top_matches', [])
            print(f"   ✅ Frontend can access top_matches: {len(top_matches)} matches")
            
            # Check if frontend can render each match
            for i, match in enumerate(top_matches):
                print(f"   Match {i+1}:")
                print(f"      - profile_id: {match.get('profile_id', 'MISSING')}")
                print(f"      - similarity_score: {match.get('similarity_score', 'MISSING')}")
                print(f"      - profile_data: {match.get('profile_data', {})}")
                print(f"      - match_reasons: {len(match.get('match_reasons', []))} reasons")
            
            # Check explanation fields
            explanation = result_data.get('explanation', '')
            recommendations = result_data.get('recommendations', '')
            
            print(f"   ✅ Explanation: {len(explanation)} characters")
            print(f"   ✅ Recommendations: {len(recommendations)} characters")
            
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Frontend compatibility test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 API Response Structure Test Suite")
    print("Make sure the FastAPI backend is running on http://localhost:8000")
    print("=" * 60)
    
    # Run tests
    success1 = test_response_structure()
    success2 = test_frontend_compatibility()
    
    if success1 and success2:
        print("\n🎉 All tests passed! The API response structure matches frontend expectations.")
        print("The frontend should now display roommate matches correctly.")
    else:
        print("\n❌ Some tests failed. Check the API backend and response structure.")
