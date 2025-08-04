#!/usr/bin/env python3
"""
Integration test for the complete ZaloPay + BeEF + AI Agent system
"""

import time
import requests
import subprocess
import threading
import signal
import sys
from pathlib import Path

class IntegrationTester:
    def __init__(self):
        self.processes = []
        self.base_url = "http://localhost:5000"
        self.beef_url = "http://localhost:3000"
        
    def start_application(self):
        """Start the integrated application"""
        print("🚀 Starting integrated application...")
        
        # Change to project directory
        project_dir = Path("/home/ubuntu/integrated_project")
        
        try:
            # Start the main application
            process = subprocess.Popen(
                ["python3", "app.py"],
                cwd=project_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            self.processes.append(process)
            
            # Wait for startup
            time.sleep(10)
            print("✅ Application started")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start application: {e}")
            return False
    
    def test_main_endpoints(self):
        """Test main application endpoints"""
        print("\n🌐 Testing main endpoints...")
        
        endpoints = [
            ("/", "ZaloPay Merchant Portal"),
            ("/auth-gateway", "Auth Gateway"),
            ("/register", "Registration Form"),
            ("/solutions", "Solutions"),
            ("/faq", "FAQ")
        ]
        
        for endpoint, expected_content in endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                if response.status_code == 200:
                    if expected_content.lower() in response.text.lower():
                        print(f"✅ {endpoint} - Working correctly")
                    else:
                        print(f"⚠️  {endpoint} - Accessible but content may be incorrect")
                else:
                    print(f"❌ {endpoint} - Status: {response.status_code}")
            except Exception as e:
                print(f"❌ {endpoint} - Error: {e}")
    
    def test_ai_agent_endpoints(self):
        """Test AI Agent endpoints"""
        print("\n🤖 Testing AI Agent endpoints...")
        
        # Test initialize
        try:
            response = requests.post(f"{self.base_url}/api/ai-auth/initialize", timeout=30)
            if response.status_code == 200:
                print("✅ AI Agent initialize - Working")
            else:
                print(f"❌ AI Agent initialize - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ AI Agent initialize - Error: {e}")
        
        # Test status
        try:
            response = requests.get(f"{self.base_url}/api/ai-auth/status", timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ AI Agent status - Running: {data.get('running', False)}")
            else:
                print(f"❌ AI Agent status - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ AI Agent status - Error: {e}")
    
    def test_beef_integration(self):
        """Test BeEF integration"""
        print("\n🥩 Testing BeEF integration...")
        
        try:
            # Test BeEF admin panel
            response = requests.get(f"{self.beef_url}/ui/panel", timeout=10)
            if response.status_code == 200:
                print("✅ BeEF admin panel - Accessible")
            else:
                print(f"❌ BeEF admin panel - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ BeEF admin panel - Error: {e}")
        
        try:
            # Test BeEF hook script
            response = requests.get(f"{self.beef_url}/hook.js", timeout=10)
            if response.status_code == 200:
                print("✅ BeEF hook script - Available")
            else:
                print(f"❌ BeEF hook script - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ BeEF hook script - Error: {e}")
    
    def test_auth_flow(self):
        """Test authentication flow"""
        print("\n🔐 Testing authentication flow...")
        
        # Test auth gateway page
        try:
            response = requests.get(f"{self.base_url}/auth-gateway", timeout=10)
            if response.status_code == 200:
                content = response.text.lower()
                if "google" in content and "apple" in content:
                    print("✅ Auth gateway - Contains auth options")
                else:
                    print("⚠️  Auth gateway - Missing auth options")
            else:
                print(f"❌ Auth gateway - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ Auth gateway - Error: {e}")
        
        # Test Google auth proxy (without credentials)
        try:
            response = requests.post(
                f"{self.base_url}/api/ai-auth/google-auth",
                json={"email": "", "password": ""},
                timeout=30
            )
            if response.status_code in [200, 400]:  # 400 is expected for empty credentials
                print("✅ Google auth proxy - Endpoint working")
            else:
                print(f"❌ Google auth proxy - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ Google auth proxy - Error: {e}")
    
    def test_performance(self):
        """Test basic performance metrics"""
        print("\n⚡ Testing performance...")
        
        # Test response times
        endpoints = ["/", "/auth-gateway", "/register"]
        
        for endpoint in endpoints:
            try:
                start_time = time.time()
                response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                end_time = time.time()
                
                response_time = (end_time - start_time) * 1000  # Convert to ms
                
                if response.status_code == 200:
                    if response_time < 1000:  # Less than 1 second
                        print(f"✅ {endpoint} - Response time: {response_time:.0f}ms")
                    else:
                        print(f"⚠️  {endpoint} - Slow response: {response_time:.0f}ms")
                else:
                    print(f"❌ {endpoint} - Failed: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ {endpoint} - Error: {e}")
    
    def cleanup(self):
        """Clean up processes"""
        print("\n🧹 Cleaning up...")
        
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except:
                try:
                    process.kill()
                except:
                    pass
        
        print("✅ Cleanup completed")
    
    def run_tests(self):
        """Run all integration tests"""
        print("🧪 Starting Integration Tests")
        print("=" * 60)
        
        try:
            # Start application
            if not self.start_application():
                print("❌ Failed to start application, aborting tests")
                return
            
            # Run tests
            self.test_main_endpoints()
            self.test_ai_agent_endpoints()
            self.test_beef_integration()
            self.test_auth_flow()
            self.test_performance()
            
            print("\n" + "=" * 60)
            print("🎉 Integration tests completed!")
            
        except KeyboardInterrupt:
            print("\n⚠️  Tests interrupted by user")
        except Exception as e:
            print(f"\n❌ Tests failed with error: {e}")
        finally:
            self.cleanup()

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n⚠️  Received interrupt signal, cleaning up...")
    sys.exit(0)

if __name__ == "__main__":
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Run tests
    tester = IntegrationTester()
    tester.run_tests()

