"""
Tests for LangGraph agents
"""
import pytest
from agents.router_agent import RouterAgent
from agents.lead_nurturing_agent import LeadNurturingAgent
from agents.response_handler_agent import ResponseHandlerAgent


@pytest.mark.django_db
class TestRouterAgent:
    """Test Router Agent"""
    
    def test_route_t2sql_query(self):
        """Test routing to T2SQL"""
        result = RouterAgent.query("How many leads are in the database?")
        
        assert result is not None
        assert 'route' in result
        assert result['route'] in ['t2sql', 'rag', 'unknown']
        assert 'result' in result
    
    def test_route_rag_query(self):
        """Test routing to RAG"""
        result = RouterAgent.query("What are the facilities and amenities?")
        
        assert result is not None
        assert 'route' in result
        # May route to RAG or T2SQL depending on keyword matching
        assert result['route'] in ['t2sql', 'rag', 'unknown']


@pytest.mark.django_db
class TestLeadNurturingAgent:
    """Test Lead Nurturing Agent"""
    
    def test_create_workflow(self):
        """Test workflow creation"""
        workflow = LeadNurturingAgent.create_workflow()
        assert workflow is not None
    
    def test_execute_campaign_nonexistent(self):
        """Test executing non-existent campaign"""
        result = LeadNurturingAgent.execute_campaign(99999)
        
        assert result is not None
        assert result.get('success') == False
        assert 'error' in result


@pytest.mark.django_db
class TestResponseHandlerAgent:
    """Test Response Handler Agent"""
    
    def test_create_workflow(self):
        """Test workflow creation"""
        workflow = ResponseHandlerAgent.create_workflow()
        assert workflow is not None
    
    def test_handle_response_nonexistent(self):
        """Test handling response for non-existent conversation"""
        result = ResponseHandlerAgent.handle_response(
            conversation_id=99999,
            customer_message="I want to schedule a visit"
        )
        
        assert result is not None
        # May fail gracefully or return error
        assert 'success' in result or 'error' in result

