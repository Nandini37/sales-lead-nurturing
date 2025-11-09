"""
Tests for campaigns API endpoints
"""
import pytest
from django.test import Client
from models.campaign import Campaign, CampaignLead


@pytest.mark.django_db
class TestCampaignsAPI:
    """Test campaigns endpoints"""
    
    def test_create_campaign(self, client, test_user):
        """Test campaign creation"""
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'testpass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.post(
            '/api/campaigns/',
            {
                'name': 'New Campaign',
                'campaign_project': 'Altura',
                'message_channel': 'Email',
                'sales_offer_details': 'Special offer',
                'filter_criteria': {'project_enquired': 'Altura'}
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert Campaign.objects.filter(name='New Campaign').exists()
    
    def test_list_campaigns(self, client, test_campaign):
        """Test listing campaigns"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.get(
            '/api/campaigns/',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        campaigns = response.json()
        assert isinstance(campaigns, list)
        assert len(campaigns) > 0
    
    def test_get_campaign(self, client, test_campaign):
        """Test getting a specific campaign"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.get(
            f'/api/campaigns/{test_campaign.id}',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['id'] == test_campaign.id
        assert data['name'] == test_campaign.name
    
    def test_get_campaign_metrics(self, client, test_campaign):
        """Test getting campaign metrics"""
        from django.contrib.auth.models import User
        user = User.objects.create_user('testuser', 'test@example.com', 'pass123')
        
        login_response = client.post(
            '/api/auth/login',
            {'username': 'testuser', 'password': 'pass123'},
            content_type='application/json'
        )
        token = login_response.json()['access_token']
        
        response = client.get(
            f'/api/campaigns/{test_campaign.id}/metrics',
            HTTP_AUTHORIZATION=f'Bearer {token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert 'leads_shortlisted' in data
        assert 'messages_sent' in data
        assert 'unique_leads_responded' in data
        assert 'unique_leads_goal_achieved' in data

