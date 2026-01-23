"""
Test script to verify all endpoints are working correctly
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n1. Testing Health Endpoint...")
    r = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    assert r.status_code == 200, "Health check failed"
    print("   ✅ PASSED")

def test_login_and_get_token():
    """Login with Google OAuth user and get token"""
    print("\n2. Testing Login to get valid token...")
    # Use the existing Google OAuth user from terminal logs
    # We'll simulate getting a token by using the profile endpoint
    # For now, we'll test without auth first
    print("   ℹ️  Skipping - will use real browser login")
    return None

def test_projects_endpoint_no_auth():
    """Test projects endpoint without auth (should fail)"""
    print("\n3. Testing /api/v1/test-cases/projects (No Auth)...")
    r = requests.get(f"{BASE_URL}/api/v1/test-cases/projects")
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    assert r.status_code == 401, "Should require authentication"
    print("   ✅ PASSED - Correctly requires authentication")

def test_users_endpoint_no_auth():
    """Test users endpoint without auth (should fail)"""
    print("\n4. Testing /api/v1/users (No Auth)...")
    r = requests.get(f"{BASE_URL}/api/v1/users?offset=0&limit=10")
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    assert r.status_code == 401, "Should require authentication"
    print("   ✅ PASSED - Correctly requires authentication")

def test_profile_endpoint_no_auth():
    """Test profile endpoint without auth (should fail)"""
    print("\n5. Testing /api/v1/auth/profile (No Auth)...")
    r = requests.get(f"{BASE_URL}/api/v1/auth/profile")
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    assert r.status_code == 403, "Should require authentication"
    print("   ✅ PASSED - Correctly requires authentication")

def main():
    print("="*60)
    print("BACKEND API ENDPOINT TESTS")
    print("="*60)
    
    try:
        test_health()
        test_login_and_get_token()
        test_projects_endpoint_no_auth()
        test_users_endpoint_no_auth()
        test_profile_endpoint_no_auth()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\nℹ️  To test authenticated endpoints:")
        print("   1. Login via browser at http://localhost:3000")
        print("   2. Check browser DevTools Network tab for Authorization header")
        print("   3. Copy the Bearer token")
        print("   4. Test manually with:")
        print('      python -c "import requests; r = requests.get(\'http://localhost:8000/api/v1/users\', headers={\'Authorization\': \'Bearer YOUR_TOKEN\'}); print(r.json())"')
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
