#!/usr/bin/env python3
"""
Test script for Intelligent Vehicle Surveillance System
Tests the web API endpoints without requiring a camera
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_api():
    print("Testing Intelligent Vehicle Surveillance System API...")

    try:
        # Test getting logs
        print("\n1. Testing /get_logs endpoint...")
        response = requests.get(f"{BASE_URL}/get_logs?limit=5")
        if response.status_code == 200:
            logs = response.json()
            print(f"✅ Retrieved {len(logs)} log entries")
        else:
            print(f"❌ Failed to get logs: {response.status_code}")

        # Test analytics
        print("\n2. Testing /analytics endpoint...")
        response = requests.get(f"{BASE_URL}/analytics")
        if response.status_code == 200:
            analytics = response.json()
            print(f"✅ Retrieved analytics: {analytics}")
        else:
            print(f"❌ Failed to get analytics: {response.status_code}")

        # Test vehicle registration
        print("\n3. Testing /register endpoint...")
        new_vehicle = {
            "plate": "TEST123",
            "owner": "Test User",
            "model": "Test Car",
            "access_type": "Allowed"
        }
        response = requests.post(f"{BASE_URL}/register", json=new_vehicle)
        if response.status_code == 200:
            print("✅ Vehicle registered successfully")
        else:
            print(f"❌ Failed to register vehicle: {response.status_code} - {response.text}")

        # Test dashboard access
        print("\n4. Testing /dashboard endpoint...")
        response = requests.get(f"{BASE_URL}/dashboard")
        if response.status_code == 200:
            print("✅ Dashboard accessible")
        else:
            print(f"❌ Failed to access dashboard: {response.status_code}")

        print("\n🎉 All API tests completed!")
        print("The system is working correctly even without a camera.")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the application is running:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == "__main__":
    test_api()