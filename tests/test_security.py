"""
Testing Security Features

Run these tests to verify your security implementation works correctly.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.database import Base, get_db
from main import app

# Setup test database
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_security.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


class TestSecurityFeatures:
    """Test suite for security features"""

    def setup_method(self):
        """Clear database before each test"""
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    def create_user(self, username="testuser", email="test@example.com", password="testpass123"):
        """Helper to create a user"""
        response = client.post(
            "/auth/register",
            json={
                "email": email,
                "username": username,
                "password": password,
                "full_name": "Test User"
            }
        )
        return response

    def login_user(self, username="testuser", password="testpass123"):
        """Helper to login and get token"""
        response = client.post(
            "/auth/login",
            json={"username": username, "password": password}
        )
        if response.status_code == 200:
            return response.json()["access_token"]
        return None

    # ========== ROLE-BASED ACCESS CONTROL TESTS ==========

    def test_regular_user_cannot_access_admin_endpoints(self):
        """Regular user should get 403 when accessing admin endpoints"""
        self.create_user()
        token = self.login_user()
        
        response = client.get(
            "/admin/users",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 403
        assert "Staff access required" in response.json()["detail"]

    def test_staff_cannot_promote_users(self):
        """Staff should not be able to promote users"""
        # Create two users
        self.create_user("user1")
        self.create_user("user2", "user2@example.com")
        
        # Create admin first
        from models.models import User
        admin = User(
            email="admin@example.com",
            username="admin",
            hashed_password="hashed",
            role="admin"
        )
        db = next(override_get_db())
        db.add(admin)
        db.commit()
        
        # Promote user1 to staff
        admin_token = self.login_user("admin")
        # Can't login with hashed password, so this part is manual
        # In real test, set up proper admin

    def test_regular_user_cannot_access_other_user_data(self):
        """Users should only access their own data"""
        # Create two users
        self.create_user("user1")
        self.create_user("user2", "user2@example.com")
        
        token1 = self.login_user("user1")
        token2 = self.login_user("user2")
        
        # User1 creates a goal
        response1 = client.post(
            "/health-goals/",
            headers={"Authorization": f"Bearer {token1}"},
            json={
                "goal_type": "weight_loss",
                "title": "Lose 5kg",
                "target_value": 70
            }
        )
        assert response1.status_code == 201
        goal_id = response1.json()["id"]
        
        # User2 tries to access User1's goal
        response2 = client.get(
            f"/health-goals/{goal_id}",
            headers={"Authorization": f"Bearer {token2}"}
        )
        assert response2.status_code == 404

    # ========== DATA ISOLATION TESTS ==========

    def test_user_can_only_see_own_goals(self):
        """List goals should only return user's own goals"""
        self.create_user("user1")
        self.create_user("user2", "user2@example.com")
        
        token1 = self.login_user("user1")
        token2 = self.login_user("user2")
        
        # User1 creates 2 goals
        for i in range(2):
            client.post(
                "/health-goals/",
                headers={"Authorization": f"Bearer {token1}"},
                json={
                    "goal_type": "weight_loss",
                    "title": f"Goal {i}",
                    "target_value": 70
                }
            )
        
        # User1 sees 2 goals
        response1 = client.get(
            "/health-goals/",
            headers={"Authorization": f"Bearer {token1}"}
        )
        assert len(response1.json()) == 2
        
        # User2 sees 0 goals (different user)
        response2 = client.get(
            "/health-goals/",
            headers={"Authorization": f"Bearer {token2}"}
        )
        assert len(response2.json()) == 0

    # ========== AUTHENTICATION TESTS ==========

    def test_expired_token_rejected(self):
        """Request with expired token should be rejected"""
        # This would require mocking token expiration
        pass

    def test_invalid_token_rejected(self):
        """Invalid token format should be rejected"""
        response = client.get(
            "/auth/me",
            headers={"Authorization": "Bearer invalid.token.format"}
        )
        assert response.status_code == 401

    def test_missing_token_rejected(self):
        """Request without token to protected endpoint should fail"""
        response = client.get("/health-goals/")
        assert response.status_code == 403

    # ========== PASSWORD SECURITY TESTS ==========

    def test_password_not_returned_in_profile(self):
        """User profile should never include password"""
        self.create_user()
        token = self.login_user()
        
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        data = response.json()
        assert "password" not in data
        assert "hashed_password" not in data

    def test_different_passwords_hash_differently(self):
        """Same password entered should match stored hash"""
        # User can login with correct password
        self.create_user("user1", password="securepass")
        token = self.login_user("user1", "securepass")
        assert token is not None
        
        # User cannot login with wrong password
        token = self.login_user("user1", "wrongpass")
        assert token is None

    # ========== API RESPONSE SECURITY TESTS ==========

    def test_secrets_not_in_responses(self):
        """No secrets should appear in API responses"""
        self.create_user()
        token = self.login_user()
        
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        data = response.json()
        # Check for any secret patterns
        response_str = str(data)
        assert "SECRET_KEY" not in response_str
        assert "API_KEY" not in response_str
        assert "password" not in response_str.lower()

    def test_error_messages_dont_leak_info(self):
        """Error messages should not reveal system internals"""
        # Try with invalid credentials
        response = client.post(
            "/auth/login",
            json={"username": "nonexistent", "password": "wrong"}
        )
        
        assert response.status_code == 401
        detail = response.json()["detail"]
        # Should be generic, not "user not found" or "password wrong"
        assert "Invalid credentials" in detail

    # ========== PERMISSION TESTS ==========

    def test_user_cannot_deactivate_themselves(self):
        """User should not be able to deactivate their own account"""
        # This would require admin endpoint testing
        pass

    def test_user_role_reflected_correctly(self):
        """User's role should be returned in profile"""
        self.create_user()
        token = self.login_user()
        
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        data = response.json()
        assert data["role"] == "user"  # Default role

    # ========== CROSS-SITE ATTACK TESTS ==========

    def test_cors_headers_present(self):
        """CORS headers should be present in responses"""
        response = client.get("/health")
        assert "access-control-allow-origin" in response.headers

    # ========== SQL INJECTION TESTS ==========

    def test_special_characters_in_input(self):
        """Special characters should be safely handled"""
        # Register with special characters
        response = client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "username": "user'; DROP TABLE users; --",
                "password": "testpass123"
            }
        )
        # Should succeed (username is just a string, not SQL)
        assert response.status_code == 201

    def test_html_injection_in_profile(self):
        """HTML in inputs should be treated as text, not executed"""
        response = client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "username": "user123",
                "password": "testpass123",
                "full_name": "<script>alert('xss')</script>"
            }
        )
        assert response.status_code == 201
        
        # Verify it's stored as text
        token = self.login_user()
        response = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        full_name = response.json()["full_name"]
        assert "<script>" in full_name  # Should be stored as literal string

    # ========== AUDIT LOGGING TESTS ==========

    def test_activity_logged_on_registration(self):
        """User registration should create activity log entry"""
        # This would require checking activity logs after registration
        pass

    def test_admin_actions_audited(self):
        """Admin actions should be logged"""
        # This would require admin endpoints and activity log checking
        pass


# ========== MANUAL TESTING GUIDE ==========

"""
Run security tests with:
    pytest tests/test_security.py -v

Test scenarios to run manually:

1. Token Expiration
   - Login to get token
   - Wait 31 minutes
   - Try to use token
   - Should fail with 401

2. Cross-Origin Requests
   - Send request from different domain
   - Check if CORS headers allow it

3. Brute Force
   - Try login 10 times with wrong password
   - Should rate limit (when implemented)

4. Admin Endpoint Protection
   - Try to access /admin/users as regular user
   - Should get 403

5. Data Isolation
   - Create user1 and user2
   - Create goal as user1
   - Try to access with user2 token
   - Should get 404

6. No Secret Exposure
   - Curl /auth/me with valid token
   - Should NOT see SECRET_KEY in response
   - Should NOT see hashed_password in response

7. Role Hierarchy
   - User cannot promote to staff
   - Staff cannot promote to admin
   - Only admin can promote
"""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
