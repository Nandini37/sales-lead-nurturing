"""
Tests for leads API endpoints
"""
import pytest
from django.test import Client
from models.lead import Lead


@pytest.mark.django_db
class TestLeadsAPI:
    """Test leads endpoints"""
    
    def test_shortlist_leads_success(self, client, sample_leads):
        """Test successful lead shortlisting"""
        # Get JWT token first
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        # Test shortlisting
        response = client.post(
            '/api/leads/shortlist',
            {
                'project_enquired': 'Altura',
                'unit_type': ['2 bed'],
                'budget_min': 200000,
                'budget_max': 600000
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'count' in data['data']
        assert 'leads' in data['data']
    
    def test_shortlist_insufficient_filters(self, client):
        """Test shortlisting with less than 2 filters"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.post(
            '/api/leads/shortlist',
            {
                'project_enquired': 'Altura'
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 400
        assert 'at least 2' in response.json()['message'].lower()
    
    def test_list_leads(self, client, sample_leads):
        """Test listing leads"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.get(
            '/api/leads/',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        leads = response.json()
        assert isinstance(leads, list)
        assert len(leads) > 0
    
    def test_get_lead(self, client, test_lead):
        """Test getting a specific lead"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.get(
            f'/api/leads/{test_lead.id}',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_lead.id
        assert data['email'] == test_lead.email

