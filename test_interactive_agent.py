#!/usr/bin/env python3
"""
Test script for Interactive AI Agent Authentication System
"""

import time
import requests
import json
from pathlib import Path

class InteractiveAgentTester:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.interactive_api = f"{self.base_url}/api/interactive-auth"
        
    def test_initialize_agent(self):
        """Test initializing interactive agent"""
        print("🚀 Testing Interactive Agent Initialization...")
        
        try:
            response = requests.post(f"{self.interactive_api}/initialize", timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print("✅ Interactive Agent initialized successfully")
                    return True
                else:
                    print(f"❌ Failed to initialize: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_create_session(self, provider='google'):
        """Test creating interactive session"""
        print(f"🔧 Testing session creation for {provider}...")
        
        try:
            response = requests.post(
                f"{self.interactive_api}/create-session",
                json={'provider': provider},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    session_id = result['session_id']
                    print(f"✅ Session created: {session_id}")
                    return session_id
                else:
                    print(f"❌ Failed to create session: {result.get('error', 'Unknown error')}")
                    return None
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return None
    
    def test_mock_interface(self, session_id):
        """Test mock interface generation"""
        print(f"🎨 Testing mock interface for session {session_id}...")
        
        try:
            response = requests.get(
                f"{self.interactive_api}/mock-interface/{session_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                html_content = response.text
                if len(html_content) > 1000 and 'Sign in' in html_content:
                    print("✅ Mock interface generated successfully")
                    print(f"   HTML length: {len(html_content)} characters")
                    
                    # Save to file for inspection
                    with open(f'/tmp/mock_interface_{session_id}.html', 'w') as f:
                        f.write(html_content)
                    print(f"   Saved to: /tmp/mock_interface_{session_id}.html")
                    
                    return True
                else:
                    print("❌ Mock interface seems incomplete")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_submit_field(self, session_id, field_type='email', value='test@example.com'):
        """Test field submission"""
        print(f"📝 Testing field submission: {field_type} = {value}")
        
        try:
            response = requests.post(
                f"{self.interactive_api}/submit-field",
                json={
                    'session_id': session_id,
                    'field_type': field_type,
                    'value': value
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print(f"✅ Field submitted successfully: {result.get('message', 'OK')}")
                    return True
                else:
                    print(f"⚠️  Field submission failed: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_submit_credentials(self, session_id, email='test@example.com', password='testpass'):
        """Test credential submission"""
        print(f"🔐 Testing credential submission for session {session_id}")
        
        try:
            response = requests.post(
                f"{self.interactive_api}/submit-credentials",
                json={
                    'session_id': session_id,
                    'email': email,
                    'password': password
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print(f"✅ Credentials submitted successfully: {result.get('message', 'OK')}")
                    return True
                else:
                    print(f"⚠️  Credential submission failed: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_agent_status(self):
        """Test agent status"""
        print("📊 Testing agent status...")
        
        try:
            response = requests.get(f"{self.interactive_api}/status", timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print(f"✅ Agent Status:")
                    print(f"   Running: {result.get('running', False)}")
                    print(f"   Active Sessions: {result.get('active_sessions', 0)}")
                    print(f"   Session IDs: {result.get('sessions', [])}")
                    return True
                else:
                    print(f"❌ Status check failed: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_cleanup_session(self, session_id):
        """Test session cleanup"""
        print(f"🧹 Testing session cleanup for {session_id}")
        
        try:
            response = requests.delete(
                f"{self.interactive_api}/cleanup-session/{session_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print("✅ Session cleaned up successfully")
                    return True
                else:
                    print(f"❌ Cleanup failed: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def test_cleanup_all(self):
        """Test cleanup all resources"""
        print("🧹 Testing cleanup all resources...")
        
        try:
            response = requests.delete(f"{self.interactive_api}/cleanup-all", timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print("✅ All resources cleaned up successfully")
                    return True
                else:
                    print(f"❌ Cleanup all failed: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return False
    
    def run_full_test_suite(self):
        """Run complete test suite"""
        print("🧪 Starting Interactive AI Agent Test Suite")
        print("=" * 60)
        
        results = {
            'initialize': False,
            'create_session': False,
            'mock_interface': False,
            'submit_field': False,
            'submit_credentials': False,
            'status': False,
            'cleanup_session': False,
            'cleanup_all': False
        }
        
        session_id = None
        
        try:
            # Test 1: Initialize Agent
            results['initialize'] = self.test_initialize_agent()
            if not results['initialize']:
                print("❌ Cannot proceed without agent initialization")
                return results
            
            time.sleep(2)
            
            # Test 2: Create Session
            session_id = self.test_create_session("apple")
            results["create_session"] = session_id is not None
            if not results["create_session"]:
                print("❌ Cannot proceed without session creation")
                return results
            
            time.sleep(2)
            
            # Test 3: Mock Interface
            results["mock_interface"] = self.test_mock_interface(session_id)
            
            time.sleep(2)
            
            # Test 4: Submit Credentials (Apple takes both at once)
            results["submit_credentials"] = self.test_submit_credentials(session_id, "test@apple.com", "testpassword")
            
            time.sleep(2)
            
            # Test 6: Agent Status
            results['status'] = self.test_agent_status()
            
            time.sleep(2)
            
            # Test 7: Cleanup Session
            if session_id:
                results['cleanup_session'] = self.test_cleanup_session(session_id)
            
            time.sleep(2)
            
            # Test 8: Cleanup All
            results['cleanup_all'] = self.test_cleanup_all()
            
        except KeyboardInterrupt:
            print("\n⚠️  Tests interrupted by user")
            if session_id:
                self.test_cleanup_session(session_id)
            self.test_cleanup_all()
        except Exception as e:
            print(f"\n❌ Test suite failed with error: {e}")
            if session_id:
                self.test_cleanup_session(session_id)
            self.test_cleanup_all()
        
        # Print results summary
        print("\n" + "=" * 60)
        print("📊 Test Results Summary:")
        print("=" * 60)
        
        passed = sum(1 for result in results.values() if result)
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.replace('_', ' ').title():.<30} {status}")
        
        print("-" * 60)
        print(f"Total: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 All tests passed! Interactive AI Agent is working correctly.")
        elif passed >= total * 0.7:
            print("⚠️  Most tests passed. Some issues may need attention.")
        else:
            print("❌ Many tests failed. System needs debugging.")
        
        return results

def main():
    """Main test function"""
    tester = InteractiveAgentTester()
    
    print("Interactive AI Agent Test Suite")
    print("This will test the new interactive authentication system")
    print("Make sure the Flask application is running on localhost:5000")
    print()
    
    input("Press Enter to start tests...")
    
    results = tester.run_full_test_suite()
    
    print("\nTest completed. Check the results above.")
    return results

if __name__ == "__main__":
    main()

