"""
Tests for services
"""
import pytest
from services.message_service import MessageService
from models.lead import Lead


@pytest.mark.django_db
class TestMessageService:
    """Test Message Service"""
    
    def test_generate_personalized_message(self, test_lead):
        """Test message generation"""
        message = MessageService.generate_personalized_message(
            lead=test_lead,
            campaign_project='Altura',
            sales_offer='Special discount available'
        )
        
        assert isinstance(message, str)
        assert len(message) > 0
        # Should contain lead name
        assert test_lead.name in message or 'Dear' in message
    
    def test_build_lead_context(self, test_lead):
        """Test lead context building"""
        context = MessageService._build_lead_context(test_lead)
        
        assert isinstance(context, str)
        assert test_lead.name in context
        assert test_lead.email in context

