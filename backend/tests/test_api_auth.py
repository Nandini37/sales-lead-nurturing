"""
Tests for authentication API endpoints
"""
import pytest
import json
from django.test import Client
from django.contrib.auth.models import User
from jose import jwt
from django.conf import settings


@pytest.mark.django_db
class TestAuthAPI:
    """Test authentication endpoints"""
    
    def test_register_user(self, client):
        """Test user registration"""
        # Django Ninja expects JSON body for POST requests
        response = client.post(
            '/api/auth/register',
            data=json.dumps({
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password': 'securepass123'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        assert response.json()['status'] == 'success'
        assert User.objects.filter(username='newuser').exists()
    
    def test_register_duplicate_username(self, client):
        """Test registration with duplicate username"""
        User.objects.create_user(
            username='existing',
            email='existing@example.com',
            password='pass123'
        )
        
        response = client.post(
            '/api/auth/register',
            data=json.dumps({
                'username': 'existing',
                'email': 'new@example.com',
                'password': 'pass123'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        assert 'already exists' in response.json()['message'].lower()
    
    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'testuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert 'access_token' in data
        assert data['token_type'] == 'bearer'
        assert 'expires_in' in data
        
        # Verify token is valid
        token = data['access_token']
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        assert payload['sub'] == 'testuser'
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'nonexistent',
                'password': 'wrongpass'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 401
        assert 'invalid' in response.json()['message'].lower()

