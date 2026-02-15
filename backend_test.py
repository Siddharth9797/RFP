import requests
import sys
import time
import json
from datetime import datetime
from pathlib import Path

class RFPPlatformTester:
    def __init__(self, base_url="https://propcraft-17.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_rfp_id = None
        self.test_proposal_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        if self.token and 'Authorization' not in test_headers:
            test_headers['Authorization'] = f'Bearer {self.token}'

        # Remove Content-Type for file uploads
        if files:
            test_headers.pop('Content-Type', None)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files, headers=test_headers)
                else:
                    response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return success, response.json() if response.content else {}
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test basic health endpoint"""
        success, response = self.run_test(
            "Health Check",
            "GET",
            "health",
            200
        )
        return success

    def test_register(self):
        """Test user registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_data = {
            "name": "Test User",
            "email": f"test{timestamp}@rfp.ai",
            "password": "test123"
        }
        
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data=test_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            print(f"   Token obtained: {self.token[:20]}...")
            return True
        return False

    def test_login(self):
        """Test user login with existing credentials"""
        # First register a user
        timestamp = datetime.now().strftime('%H%M%S')
        register_data = {
            "name": "Login Test User",
            "email": f"logintest{timestamp}@rfp.ai",
            "password": "test123"
        }
        
        # Register first
        reg_success, _ = self.run_test(
            "Register for Login Test",
            "POST",
            "auth/register",
            200,
            data=register_data
        )
        
        if not reg_success:
            return False
        
        # Now test login
        login_data = {
            "email": register_data["email"],
            "password": register_data["password"]
        }
        
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            # Update token for subsequent tests
            self.token = response['access_token']
            self.user_id = response['user']['id']
            return True
        return False

    def create_sample_rfp_file(self):
        """Create a sample RFP file for testing"""
        try:
            from docx import Document
            
            # Create a proper DOCX file
            doc = Document()
            doc.add_heading('Request for Proposal: Web Application Development', 0)
            doc.add_paragraph('Organization: TechCorp Industries')
            doc.add_paragraph('Deadline: 2025-12-31')
            doc.add_paragraph('')
            doc.add_heading('Requirements:', level=1)
            
            requirements = [
                "Develop a full-stack web application",
                "Must support 10,000 concurrent users", 
                "Cloud infrastructure required",
                "Budget: $500,000",
                "GDPR compliance mandatory",
                "Mobile responsive design required",
                "API integration capabilities",
                "Real-time data processing",
                "Multi-language support",
                "Advanced security features"
            ]
            
            for i, req in enumerate(requirements, 1):
                doc.add_paragraph(f"{i}. {req}")
            
            file_path = Path("/tmp/sample_rfp.docx")
            doc.save(file_path)
            return file_path
            
        except ImportError:
            # Fallback to text file if docx not available
            content = """Request for Proposal: Web Application Development
Organization: TechCorp Industries
Deadline: 2025-12-31

Requirements:
1. Develop a full-stack web application
2. Must support 10,000 concurrent users
3. Cloud infrastructure required
4. Budget: $500,000
5. GDPR compliance mandatory
6. Mobile responsive design required
7. API integration capabilities
8. Real-time data processing
9. Multi-language support
10. Advanced security features"""
            
            file_path = Path("/tmp/sample_rfp.txt")
            with open(file_path, 'w') as f:
                f.write(content)
            return file_path

    def test_rfp_upload(self):
        """Test RFP file upload"""
        if not self.token:
            print("❌ No token available for RFP upload test")
            return False
        
        # Create sample file
        file_path = self.create_sample_rfp_file()
        
        # Test with .txt file first (should fail due to validation)
        with open(file_path, 'rb') as f:
            files = {'file': ('sample_rfp.txt', f, 'text/plain')}
            form_data = {
                'title': 'Web Application Development RFP',
                'organization': 'TechCorp Industries',
                'deadline': '2025-12-31'
            }
            
            success, response = self.run_test(
                "RFP Upload (TXT - should fail)",
                "POST",
                "rfp/upload",
                400,  # Expecting failure for .txt files
                data=form_data,
                files=files
            )
        
        # Now create a .pdf file (rename the same content)
        pdf_path = Path("/tmp/sample_rfp.pdf")
        with open(file_path, 'rb') as src, open(pdf_path, 'wb') as dst:
            dst.write(src.read())
        
        # Test with .pdf file (should work, but might fail parsing)
        with open(pdf_path, 'rb') as f:
            files = {'file': ('sample_rfp.pdf', f, 'application/pdf')}
            form_data = {
                'title': 'Web Application Development RFP',
                'organization': 'TechCorp Industries',
                'deadline': '2025-12-31'
            }
            
            success, response = self.run_test(
                "RFP Upload (PDF)",
                "POST",
                "rfp/upload",
                200,
                data=form_data,
                files=files
            )
            
            if success and 'id' in response:
                self.test_rfp_id = response['id']
                print(f"   RFP ID: {self.test_rfp_id}")
                return True
        
        return False

    def test_rfp_list(self):
        """Test getting RFP list"""
        if not self.token:
            print("❌ No token available for RFP list test")
            return False
        
        success, response = self.run_test(
            "Get RFP List",
            "GET",
            "rfp/list",
            200
        )
        
        if success:
            print(f"   Found {len(response)} RFPs")
            return True
        return False

    def test_rfp_detail(self):
        """Test getting RFP details"""
        if not self.token or not self.test_rfp_id:
            print("❌ No token or RFP ID available for RFP detail test")
            return False
        
        success, response = self.run_test(
            "Get RFP Detail",
            "GET",
            f"rfp/{self.test_rfp_id}",
            200
        )
        
        if success:
            print(f"   RFP Status: {response.get('status', 'unknown')}")
            return True
        return False

    def test_rfp_analysis(self):
        """Test RFP analysis"""
        if not self.token or not self.test_rfp_id:
            print("❌ No token or RFP ID available for analysis test")
            return False
        
        # Start analysis
        success, response = self.run_test(
            "Start RFP Analysis",
            "POST",
            f"rfp/{self.test_rfp_id}/analyze",
            200
        )
        
        if not success:
            return False
        
        print("   Waiting for analysis to complete...")
        
        # Poll for completion (max 60 seconds)
        for i in range(12):  # 12 * 5 = 60 seconds
            time.sleep(5)
            success, response = self.run_test(
                f"Check Analysis Status (attempt {i+1})",
                "GET",
                f"rfp/{self.test_rfp_id}",
                200
            )
            
            if success:
                status = response.get('status', 'unknown')
                print(f"   Status: {status}")
                
                if status == 'analyzed':
                    print("   ✅ Analysis completed successfully")
                    analysis_result = response.get('analysis_result')
                    if analysis_result:
                        print(f"   Requirements found: {len(analysis_result.get('requirements', []))}")
                        print(f"   Compliance score: {analysis_result.get('compliance_score', 'N/A')}")
                    return True
                elif status == 'failed':
                    print("   ❌ Analysis failed")
                    return False
        
        print("   ⚠️ Analysis timeout after 60 seconds")
        return False

    def test_proposal_generation(self):
        """Test proposal generation"""
        if not self.token or not self.test_rfp_id:
            print("❌ No token or RFP ID available for proposal generation test")
            return False
        
        # Start proposal generation
        success, response = self.run_test(
            "Start Proposal Generation",
            "POST",
            f"proposal/generate/{self.test_rfp_id}",
            200
        )
        
        if not success:
            return False
        
        print("   Waiting for proposal generation to complete...")
        
        # Poll for completion (max 60 seconds)
        for i in range(12):  # 12 * 5 = 60 seconds
            time.sleep(5)
            success, response = self.run_test(
                f"Check Proposal Status (attempt {i+1})",
                "GET",
                f"rfp/{self.test_rfp_id}",
                200
            )
            
            if success:
                status = response.get('status', 'unknown')
                print(f"   Status: {status}")
                
                if status == 'completed':
                    print("   ✅ Proposal generation completed")
                    return True
                elif status == 'failed':
                    print("   ❌ Proposal generation failed")
                    return False
        
        print("   ⚠️ Proposal generation timeout after 60 seconds")
        return False

    def test_get_proposals(self):
        """Test getting proposals for RFP"""
        if not self.token or not self.test_rfp_id:
            print("❌ No token or RFP ID available for get proposals test")
            return False
        
        success, response = self.run_test(
            "Get Proposals for RFP",
            "GET",
            f"proposal/rfp/{self.test_rfp_id}",
            200
        )
        
        if success:
            print(f"   Found {len(response)} proposals")
            if response:
                self.test_proposal_id = response[0]['id']
                print(f"   Proposal ID: {self.test_proposal_id}")
            return True
        return False

    def test_proposal_detail(self):
        """Test getting proposal details"""
        if not self.token or not self.test_proposal_id:
            print("❌ No token or proposal ID available for proposal detail test")
            return False
        
        success, response = self.run_test(
            "Get Proposal Detail",
            "GET",
            f"proposal/{self.test_proposal_id}",
            200
        )
        
        if success:
            sections = ['executive_summary', 'technical_section', 'pricing', 'compliance_matrix', 'timeline']
            for section in sections:
                has_content = bool(response.get(section, '').strip())
                print(f"   {section}: {'✅' if has_content else '❌'}")
            return True
        return False

    def test_proposal_download(self):
        """Test proposal PDF download"""
        if not self.token or not self.test_proposal_id:
            print("❌ No token or proposal ID available for proposal download test")
            return False
        
        url = f"{self.base_url}/proposal/{self.test_proposal_id}/download"
        headers = {'Authorization': f'Bearer {self.token}'}
        
        print(f"\n🔍 Testing Proposal PDF Download...")
        print(f"   URL: {url}")
        
        try:
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                content_type = response.headers.get('Content-Type', '')
                content_length = len(response.content)
                
                print(f"✅ Passed - Status: {response.status_code}")
                print(f"   Content-Type: {content_type}")
                print(f"   Content-Length: {content_length} bytes")
                
                if 'application/pdf' in content_type and content_length > 0:
                    self.tests_passed += 1
                    return True
                else:
                    print(f"❌ Invalid PDF response")
                    return False
            else:
                print(f"❌ Failed - Status: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False
        finally:
            self.tests_run += 1

    def test_error_handling(self):
        """Test various error scenarios"""
        print(f"\n🔍 Testing Error Handling...")
        
        # Test invalid login
        invalid_login = self.run_test(
            "Invalid Login",
            "POST",
            "auth/login",
            401,
            data={"email": "invalid@test.com", "password": "wrong"}
        )[0]
        
        # Test accessing non-existent RFP
        invalid_rfp = self.run_test(
            "Non-existent RFP",
            "GET",
            "rfp/invalid-id",
            404
        )[0]
        
        # Test unauthorized access (no token)
        old_token = self.token
        self.token = None
        unauthorized = self.run_test(
            "Unauthorized Access",
            "GET",
            "rfp/list",
            401
        )[0]
        self.token = old_token
        
        return invalid_login and invalid_rfp and unauthorized

def main():
    print("🚀 Starting RFP Multi-Agent AI Platform Backend Tests")
    print("=" * 60)
    
    tester = RFPPlatformTester()
    
    # Run all tests
    tests = [
        ("Health Check", tester.test_health_check),
        ("User Registration", tester.test_register),
        ("User Login", tester.test_login),
        ("RFP Upload", tester.test_rfp_upload),
        ("RFP List", tester.test_rfp_list),
        ("RFP Detail", tester.test_rfp_detail),
        ("RFP Analysis", tester.test_rfp_analysis),
        ("Proposal Generation", tester.test_proposal_generation),
        ("Get Proposals", tester.test_get_proposals),
        ("Proposal Detail", tester.test_proposal_detail),
        ("Proposal Download", tester.test_proposal_download),
        ("Error Handling", tester.test_error_handling),
    ]
    
    failed_tests = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if not test_func():
                failed_tests.append(test_name)
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            failed_tests.append(test_name)
    
    # Print final results
    print(f"\n{'='*60}")
    print(f"📊 FINAL RESULTS")
    print(f"{'='*60}")
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if failed_tests:
        print(f"\n❌ Failed Tests:")
        for test in failed_tests:
            print(f"   - {test}")
    else:
        print(f"\n✅ All tests passed!")
    
    return 0 if not failed_tests else 1

if __name__ == "__main__":
    sys.exit(main())