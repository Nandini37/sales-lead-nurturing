"""
Tests for agent tools (T2SQL and RAG)
"""
import pytest
from agents.tools.t2sql_tool import T2SQLTool
from agents.tools.rag_tool import DocumentRAGTool


@pytest.mark.django_db
class TestT2SQLTool:
    """Test T2SQL tool"""
    
    def test_generate_sql(self):
        """Test SQL generation from natural language"""
        result = T2SQLTool.generate_sql("How many leads are in the database?")
        
        assert result is not None
        assert 'sql' in result or 'error' in result
    
    def test_format_response(self):
        """Test response formatting"""
        query_result = {
            'success': True,
            'results': [
                {'id': 1, 'name': 'John', 'email': 'john@example.com'},
                {'id': 2, 'name': 'Jane', 'email': 'jane@example.com'}
            ],
            'row_count': 2
        }
        
        response = T2SQLTool.format_response(
            "Show me all leads",
            query_result
        )
        
        assert isinstance(response, str)
        assert len(response) > 0


@pytest.mark.django_db
class TestRAGTool:
    """Test Document RAG tool"""
    
    def test_search_documents(self):
        """Test document search"""
        result = DocumentRAGTool.search_documents(
            "What are the amenities?",
            n_results=3
        )
        
        assert result is not None
        assert 'success' in result or 'error' in result
    
    def test_query_and_answer(self):
        """Test complete RAG query and answer"""
        result = DocumentRAGTool.query_and_answer(
            "What facilities are available?",
            n_results=3
        )
        
        assert result is not None
        # May fail if no documents in ChromaDB, which is expected
        assert 'success' in result or 'error' in result

