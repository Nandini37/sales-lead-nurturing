"""
Pytest configuration and fixtures
"""
import pytest
import os
import django
from django.conf import settings
from django.test.utils import get_runner

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'app.settings')
django.setup()

from django.contrib.auth.models import User
from models.lead import Lead
from models.campaign import Campaign
from models.conversation import Conversation
from models.document import Document


@pytest.fixture
def test_user(db):
    """Create a test user"""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )


@pytest.fixture
def test_lead(db):
    """Create a test lead"""
    return Lead.objects.create(
        name='John Doe',
        email='john@example.com',
        phone='1234567890',
        project_enquired='Altura',
        budget=500000.00,
        unit_type='2 bed',
        lead_status='Not Connected',
        last_conversation_summary='Interested in 2 bedroom units'
    )


@pytest.fixture
def test_campaign(db, test_user):
    """Create a test campaign"""
    return Campaign.objects.create(
        name='Test Campaign',
        campaign_project='Altura',
        message_channel='Email',
        sales_offer_details='Special discount available',
        filter_criteria={
            'project_enquired': 'Altura',
            'unit_type': ['2 bed']
        },
        created_by=test_user
    )


@pytest.fixture
def sample_leads(db):
    """Create multiple test leads"""
    leads = []
    projects = ['Altura', 'Beachgate by Address', 'DLF West Park']
    unit_types = ['1 bed', '2 bed', '3 bed']
    
    for i, (project, unit_type) in enumerate(zip(projects, unit_types)):
        lead = Lead.objects.create(
            name=f'Lead {i+1}',
            email=f'lead{i+1}@example.com',
            project_enquired=project,
            budget=300000 + (i * 200000),
            unit_type=unit_type,
            lead_status='Not Connected'
        )
        leads.append(lead)
    
    return leads

