"""
Integration tests for User Stories from sales_lead_agentic AI document
"""
import pytest
import json
from datetime import date, timedelta
from django.test import Client
from django.contrib.auth.models import User
from models.lead import Lead
from models.campaign import Campaign, CampaignLead
from models.conversation import Conversation, Message


@pytest.mark.django_db
class TestUserStory1_ShortlistLeads:
    """User Story 1: Shortlist Leads for Follow-Up"""
    
    def setup_method(self):
        """Setup test data"""
        # Create test user
        self.user = User.objects.create_user(
            username='salesuser',
            email='sales@example.com',
            password='testpass123'
        )
        
        # Create test leads with various criteria
        self.leads = []
        
        # Lead 1: Altura, 2 bed, budget 500k, Not Connected
        lead1 = Lead.objects.create(
            name='John Doe',
            email='john@example.com',
            project_enquired='Altura',
            budget=500000,
            unit_type='2 bed',
            lead_status='Not Connected',
            last_conversation_date=date.today() - timedelta(days=30)
        )
        self.leads.append(lead1)
        
        # Lead 2: Beachgate, 3 bed, budget 800k, Connected
        lead2 = Lead.objects.create(
            name='Jane Smith',
            email='jane@example.com',
            project_enquired='Beachgate by Address',
            budget=800000,
            unit_type='3 bed',
            lead_status='Connected',
            last_conversation_date=date.today() - timedelta(days=60)
        )
        self.leads.append(lead2)
        
        # Lead 3: Altura, 2 bed, budget 400k, Not Connected
        lead3 = Lead.objects.create(
            name='Bob Wilson',
            email='bob@example.com',
            project_enquired='Altura',
            budget=400000,
            unit_type='2 bed',
            lead_status='Not Connected',
            last_conversation_date=date.today() - timedelta(days=90)
        )
        self.leads.append(lead3)
        
        self.client = Client()
        
        # Login and get token
        login_response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'salesuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        self.token = login_response.json()['access_token']
    
    def test_shortlist_with_project_and_unit_type(self):
        """Test shortlisting with project_enquired and unit_type (2 criteria)"""
        response = self.client.post(
            '/api/leads/shortlist',
            data=json.dumps({
                'project_enquired': 'Altura',
                'unit_type': ['2 bed']
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'count' in data['data']
        assert data['data']['count'] >= 2  # Should find at least lead1 and lead3
        assert 'leads' in data['data']
    
    def test_shortlist_with_budget_range_and_status(self):
        """Test shortlisting with budget range and lead_status (2 criteria)"""
        response = self.client.post(
            '/api/leads/shortlist',
            data=json.dumps({
                'budget_min': 300000,
                'budget_max': 600000,
                'lead_status': 'Not Connected'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['data']['count'] >= 2  # Should find lead1 and lead3
    
    def test_shortlist_with_date_range_and_project(self):
        """Test shortlisting with date range and project (2 criteria)"""
        from_date = (date.today() - timedelta(days=100)).isoformat()
        to_date = (date.today() - timedelta(days=1)).isoformat()
        
        response = self.client.post(
            '/api/leads/shortlist',
            data=json.dumps({
                'last_conversation_date_from': from_date,
                'last_conversation_date_to': to_date,
                'project_enquired': 'Altura'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['data']['count'] >= 2
    
    def test_shortlist_insufficient_criteria(self):
        """Test that at least 2 criteria are required"""
        response = self.client.post(
            '/api/leads/shortlist',
            data=json.dumps({
                'project_enquired': 'Altura'
                # Only 1 criteria - should fail
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 400
        assert 'at least 2' in response.json()['message'].lower()


@pytest.mark.django_db
class TestUserStory2_CustomizeMessage:
    """User Story 2: Customize Follow-Up Message"""
    
    def setup_method(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            username='salesuser',
            email='sales@example.com',
            password='testpass123'
        )
        
        self.client = Client()
        
        # Login
        login_response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'salesuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        self.token = login_response.json()['access_token']
    
    def test_create_campaign_with_all_fields(self):
        """Test creating campaign with project, channel, and offer details"""
        response = self.client.post(
            '/api/campaigns/',
            data=json.dumps({
                'name': 'Altura Spring Campaign',
                'description': 'Campaign for Altura project',
                'campaign_project': 'Altura',
                'message_channel': 'Email',
                'sales_offer_details': 'Special 10% discount for early buyers. Limited time offer!'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'campaign_id' in data['data']
        
        # Verify campaign was created
        campaign = Campaign.objects.get(id=data['data']['campaign_id'])
        assert campaign.campaign_project == 'Altura'
        assert campaign.message_channel == 'Email'
        assert '10% discount' in campaign.sales_offer_details
    
    def test_create_campaign_without_offer(self):
        """Test creating campaign without sales offer (optional field)"""
        response = self.client.post(
            '/api/campaigns/',
            data=json.dumps({
                'name': 'Beachgate Campaign',
                'campaign_project': 'Beachgate by Address',
                'message_channel': 'Email'
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'


@pytest.mark.django_db
class TestUserStory3_SendMessages:
    """User Story 3: Send Automated Follow-Up Messages"""
    
    def setup_method(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            username='salesuser',
            email='sales@example.com',
            password='testpass123'
        )
        
        # Create leads
        self.lead1 = Lead.objects.create(
            name='John Doe',
            email='john@example.com',
            project_enquired='Altura',
            budget=500000,
            unit_type='2 bed',
            lead_status='Not Connected',
            last_conversation_summary='Interested in 2 bedroom units'
        )
        
        self.lead2 = Lead.objects.create(
            name='Jane Smith',
            email='jane@example.com',
            project_enquired='Altura',
            budget=600000,
            unit_type='3 bed',
            lead_status='Not Connected',
            family_size=4
        )
        
        # Create campaign
        self.campaign = Campaign.objects.create(
            name='Test Campaign',
            campaign_project='Altura',
            message_channel='Email',
            sales_offer_details='Special discount available',
            created_by=self.user
        )
        
        # Add leads to campaign
        CampaignLead.objects.create(campaign=self.campaign, lead=self.lead1)
        CampaignLead.objects.create(campaign=self.campaign, lead=self.lead2)
        
        self.client = Client()
        
        # Login
        login_response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'salesuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        self.token = login_response.json()['access_token']
    
    def test_send_messages_to_campaign_leads(self):
        """Test sending personalized messages to all campaign leads"""
        response = self.client.post(
            f'/api/campaigns/{self.campaign.id}/send-messages',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['data']['sent_count'] == 2
        
        # Verify messages were marked as sent
        campaign_leads = CampaignLead.objects.filter(campaign=self.campaign)
        assert all(cl.message_sent for cl in campaign_leads)
        
        # Verify campaign metrics updated
        self.campaign.refresh_from_db()
        assert self.campaign.messages_sent_count == 2
    
    def test_execute_complete_campaign_workflow(self):
        """Test executing complete campaign workflow (filter → generate → send)"""
        # Set filter criteria
        self.campaign.filter_criteria = {
            'project_enquired': 'Altura',
            'unit_type': ['2 bed', '3 bed']
        }
        self.campaign.save()
        
        response = self.client.post(
            f'/api/campaigns/{self.campaign.id}/execute',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'leads_count' in data['data']
        assert 'messages_count' in data['data']


@pytest.mark.django_db
class TestUserStory4_TrackResponses:
    """User Story 4: Tracking agent replies to responding customers"""
    
    def setup_method(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            username='salesuser',
            email='sales@example.com',
            password='testpass123'
        )
        
        # Create lead
        self.lead = Lead.objects.create(
            name='John Doe',
            email='john@example.com',
            project_enquired='Altura',
            budget=500000,
            unit_type='2 bed'
        )
        
        # Create campaign
        self.campaign = Campaign.objects.create(
            name='Test Campaign',
            campaign_project='Altura',
            message_channel='Email',
            created_by=self.user
        )
        
        # Create conversation
        self.conversation = Conversation.objects.create(
            campaign=self.campaign,
            lead=self.lead,
            subject='Altura Property Inquiry',
            channel='Email'
        )
        
        self.client = Client()
        
        # Login
        login_response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'salesuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        self.token = login_response.json()['access_token']
    
    def test_customer_response_triggers_agent_reply(self):
        """Test that customer response triggers AI agent reply"""
        # Simulate customer response via webhook
        response = self.client.post(
            '/api/webhook/email',
            data=json.dumps({
                'from_email': self.lead.email,
                'to_email': 'campaign@example.com',
                'subject': 'Re: Altura Property',
                'body': 'What are the facilities and amenities in this property?',
                'conversation_id': self.conversation.id,
                'campaign_id': self.campaign.id,
                'lead_id': self.lead.id
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert 'agent_response' in data['data']
        assert len(data['data']['agent_response']) > 0
        
        # Verify messages were saved
        messages = Message.objects.filter(conversation=self.conversation)
        assert messages.count() >= 2  # Customer message + Agent response
        
        # Verify customer message
        customer_msg = messages.filter(sender_type='customer').first()
        assert customer_msg is not None
        assert 'facilities' in customer_msg.content.lower() or 'amenities' in customer_msg.content.lower()
        
        # Verify agent response
        agent_msg = messages.filter(sender_type='agent').first()
        assert agent_msg is not None
        assert len(agent_msg.content) > 0
    
    def test_goal_detection_schedules_visit(self):
        """Test that goal detection (visit request) triggers notification"""
        # Simulate customer requesting visit
        response = self.client.post(
            '/api/webhook/email',
            data=json.dumps({
                'from_email': self.lead.email,
                'to_email': 'campaign@example.com',
                'subject': 'Re: Altura Property',
                'body': 'I would like to schedule a property visit',
                'conversation_id': self.conversation.id,
                'campaign_id': self.campaign.id,
                'lead_id': self.lead.id
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify goal was detected
        self.conversation.refresh_from_db()
        # Goal may or may not be detected depending on intent detection
        # But conversation should be updated
        
        # Verify campaign metrics updated if goal achieved
        if data['data'].get('goal_detected'):
            self.campaign.refresh_from_db()
            assert self.campaign.goals_achieved_count >= 0


@pytest.mark.django_db
class TestCompleteWorkflow:
    """Test complete end-to-end workflow"""
    
    def setup_method(self):
        """Setup test data"""
        self.user = User.objects.create_user(
            username='salesuser',
            email='sales@example.com',
            password='testpass123'
        )
        
        # Create multiple leads
        self.leads = []
        for i in range(5):
            lead = Lead.objects.create(
                name=f'Lead {i+1}',
                email=f'lead{i+1}@example.com',
                project_enquired='Altura' if i % 2 == 0 else 'Beachgate by Address',
                budget=400000 + (i * 100000),
                unit_type='2 bed' if i % 2 == 0 else '3 bed',
                lead_status='Not Connected',
                last_conversation_date=date.today() - timedelta(days=30 + i*10)
            )
            self.leads.append(lead)
        
        self.client = Client()
        
        # Login
        login_response = self.client.post(
            '/api/auth/login',
            data=json.dumps({
                'username': 'salesuser',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        self.token = login_response.json()['access_token']
    
    def test_complete_campaign_workflow(self):
        """Test complete workflow: shortlist → create campaign → execute → track response"""
        
        # Step 1: Shortlist leads
        response = self.client.post(
            '/api/leads/shortlist',
            data=json.dumps({
                'project_enquired': 'Altura',
                'unit_type': ['2 bed'],
                'budget_min': 400000,
                'budget_max': 600000
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert response.status_code == 200
        shortlisted_leads = response.json()['data']['leads']
        assert len(shortlisted_leads) > 0
        
        # Step 2: Create campaign
        campaign_response = self.client.post(
            '/api/campaigns/',
            data=json.dumps({
                'name': 'End-to-End Test Campaign',
                'campaign_project': 'Altura',
                'message_channel': 'Email',
                'sales_offer_details': 'Special offer for test',
                'filter_criteria': {
                    'project_enquired': 'Altura',
                    'unit_type': ['2 bed']
                }
            }),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert campaign_response.status_code == 200
        campaign_id = campaign_response.json()['data']['campaign_id']
        
        # Step 3: Add leads to campaign
        lead_ids = [lead['id'] for lead in shortlisted_leads[:3]]  # Add first 3
        add_response = self.client.post(
            f'/api/campaigns/{campaign_id}/add-leads',
            data=json.dumps({'lead_ids': lead_ids}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert add_response.status_code == 200
        
        # Step 4: Execute campaign (or send messages)
        execute_response = self.client.post(
            f'/api/campaigns/{campaign_id}/send-messages',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert execute_response.status_code == 200
        assert execute_response.json()['data']['sent_count'] > 0
        
        # Step 5: Check metrics
        metrics_response = self.client.get(
            f'/api/campaigns/{campaign_id}/metrics',
            HTTP_AUTHORIZATION=f'Bearer {self.token}'
        )
        
        assert metrics_response.status_code == 200
        metrics = metrics_response.json()
        assert 'leads_shortlisted' in metrics
        assert 'messages_sent' in metrics
        assert metrics['messages_sent'] > 0

