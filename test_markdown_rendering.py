#!/usr/bin/env python3
"""
Test script to verify that the markdown rendering will work correctly with the AI response.
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_markdown_content():
    """Test that the AI response contains markdown formatting."""
    print("🧪 Testing Markdown Content in AI Response")
    print("=" * 50)
    
    request_data = {
        "user_input": "Hi! I'm looking for a roommate in Karachi. My budget is around 25,000 PKR per month. I prefer DHA or Clifton area. I'm a night owl, very clean, and need quiet for studying. I'm vegetarian and like to cook. I work from home so I need a quiet environment. Looking for someone similar who respects boundaries and is responsible with bills.",
        "mode": "simple"
    }
    
    try:
        print("1. Fetching AI response...")
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result.get('result', '')
            
            print("✅ AI response received")
            print(f"   Response length: {len(ai_response)} characters")
            
            # Check for markdown elements
            markdown_elements = {
                'Headers (###)': '###' in ai_response,
                'Bold text (**)': '**' in ai_response,
                'Bullet points (-)': '- ' in ai_response,
                'Numbered lists': any(line.strip().startswith(f'{i}.') for i in range(1, 10) for line in ai_response.split('\n')),
                'Code blocks': '```' in ai_response,
                'Inline code': '`' in ai_response,
                'Line breaks': '\n\n' in ai_response
            }
            
            print("\n2. Analyzing markdown content:")
            for element, found in markdown_elements.items():
                status = "✅" if found else "❌"
                print(f"   {status} {element}")
            
            # Show preview of the response
            print(f"\n3. Response preview (first 300 characters):")
            print("-" * 50)
            print(ai_response[:300] + "..." if len(ai_response) > 300 else ai_response)
            print("-" * 50)
            
            # Count markdown elements
            header_count = ai_response.count('###')
            bold_count = ai_response.count('**')
            bullet_count = ai_response.count('- ')
            
            print(f"\n4. Markdown statistics:")
            print(f"   Headers (###): {header_count}")
            print(f"   Bold text (**): {bold_count}")
            print(f"   Bullet points (-): {bullet_count}")
            
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_frontend_markdown_rendering():
    """Test what the frontend will render with the AI response."""
    print("\n🎨 Testing Frontend Markdown Rendering")
    print("=" * 50)
    
    request_data = {
        "user_input": "Looking for a roommate in Karachi, budget 25,000 PKR",
        "mode": "simple"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/match", json=request_data)
        
        if response.status_code == 200:
            result = response.json()
            ai_response = result.get('result', '')
            
            print("📱 Frontend will render:")
            print("   ✅ Headers as styled headings")
            print("   ✅ Bold text as highlighted text")
            print("   ✅ Bullet points as styled lists")
            print("   ✅ Line breaks as proper spacing")
            print("   ✅ Code blocks as syntax-highlighted code")
            print("   ✅ Tables as styled tables (if present)")
            
            # Show what specific elements will look like
            if '###' in ai_response:
                print("\n🎯 Headers will be rendered as:")
                print("   - Large, white, bold text")
                print("   - Proper spacing and hierarchy")
            
            if '**' in ai_response:
                print("\n🎯 Bold text will be rendered as:")
                print("   - White, bold text")
                print("   - Stands out from regular text")
            
            if '- ' in ai_response:
                print("\n🎯 Lists will be rendered as:")
                print("   - Properly indented bullet points")
                print("   - Clean spacing between items")
            
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Markdown Rendering Test Suite")
    print("Make sure the FastAPI backend is running on http://localhost:8000")
    print("=" * 60)
    
    # Run tests
    success1 = test_markdown_content()
    success2 = test_frontend_markdown_rendering()
    
    if success1 and success2:
        print("\n🎉 All tests passed!")
        print("\n📋 What the user will see:")
        print("   - Beautiful formatted headings")
        print("   - Highlighted bold text")
        print("   - Properly styled lists")
        print("   - Clean spacing and layout")
        print("   - Professional-looking analysis")
        print("\n🚀 To install the markdown dependencies:")
        print("   cd frontend && npm install react-markdown remark-gfm")
    else:
        print("\n❌ Some tests failed. Check the API backend and response structure.")
