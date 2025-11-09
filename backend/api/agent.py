"""
Agent API endpoint - Single POST endpoint for agent queries
"""
from ninja import Router
from pydantic import BaseModel
from typing import Dict
from agents.router_agent import RouterAgent
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["agent"])


class AgentQuery(BaseModel):
    query: str


@router.post("/query", response=Dict)
def agent_query(request, query_data: AgentQuery):
    """
    Submit a query to the agent
    
    The agent will route to either T2SQL or Document RAG based on the query.
    """
    try:
        result = RouterAgent.query(query_data.query)
        
        return {
            "status": "success",
            "data": {
                "query": result.get('query'),
                "route": result.get('route'),
                "result": result.get('result'),
                "metadata": result.get('metadata', {})
            }
        }
        
    except Exception as e:
        logger.error(f"Error in agent query: {e}")
        return {
            "status": "error",
            "message": str(e),
            "data": None
        }, 500

