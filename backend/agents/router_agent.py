"""
Router Agent: Decides whether to use T2SQL or Document RAG based on query
"""
from typing import Literal, TypedDict
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from django.conf import settings
import logging
from agents.tools.t2sql_tool import T2SQLTool
from agents.tools.rag_tool import DocumentRAGTool

logger = logging.getLogger(__name__)


class RouterState(TypedDict):
    """State for router agent"""
    query: str
    route: Literal["t2sql", "rag", "unknown"]
    result: str
    metadata: dict


class RouterAgent:
    """Agent that routes queries to T2SQL or Document RAG"""
    
    _llm = None
    
    @classmethod
    def get_llm(cls):
        """Get or initialize LLM"""
        if cls._llm is None:
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', '')
            cls._llm = ChatAnthropic(
                model="claude-3-sonnet-20240229",
                temperature=0.1,
                api_key=api_key
            )
        return cls._llm
    
    @staticmethod
    def route_query(state: RouterState) -> RouterState:
        """
        Determine which tool to use based on query
        
        Args:
            state: Current state with query
            
        Returns:
            Updated state with route decision
        """
        query = state.get('query', '').lower()
        
        # Keywords that suggest T2SQL (database queries)
        t2sql_keywords = [
            'count', 'how many', 'list', 'show', 'get', 'find', 'filter',
            'lead', 'campaign', 'conversation', 'message', 'status',
            'budget', 'project_enquired', 'unit_type', 'database', 'query',
            'select', 'where', 'group by', 'order by'
        ]
        
        # Keywords that suggest Document RAG (brochure questions)
        rag_keywords = [
            'facility', 'amenity', 'amenities', 'feature', 'features',
            'location', 'connectivity', 'price', 'pricing', 'unit',
            'bedroom', 'bed', 'parking', 'swimming', 'gym', 'clubhouse',
            'project', 'property', 'brochure', 'specification', 'spec'
        ]
        
        # Count matches
        t2sql_score = sum(1 for keyword in t2sql_keywords if keyword in query)
        rag_score = sum(1 for keyword in rag_keywords if keyword in query)
        
        # Decision logic
        if t2sql_score > rag_score and t2sql_score > 0:
            route = "t2sql"
        elif rag_score > 0:
            route = "rag"
        else:
            # Use LLM for ambiguous queries
            route = RouterAgent._llm_route(query)
        
        state['route'] = route
        logger.info(f"Routed query '{state.get('query')}' to {route}")
        return state
    
    @staticmethod
    def _llm_route(query: str) -> Literal["t2sql", "rag"]:
        """Use LLM to determine route for ambiguous queries"""
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a routing agent. Determine if a query should use:
- T2SQL: For queries about CRM data, leads, campaigns, filtering leads, database queries
- RAG: For queries about property features, amenities, project details, brochure information

Respond with only "t2sql" or "rag"."""),
                ("human", "Query: {query}\n\nRoute:")
            ])
            
            llm = RouterAgent.get_llm()
            chain = prompt | llm
            response = chain.invoke({"query": query})
            
            route_str = response.content.lower().strip() if hasattr(response, 'content') else str(response).lower().strip()
            
            if 't2sql' in route_str or 'sql' in route_str:
                return "t2sql"
            elif 'rag' in route_str:
                return "rag"
            else:
                return "t2sql"  # Default to T2SQL
                
        except Exception as e:
            logger.error(f"Error in LLM routing: {e}")
            return "t2sql"  # Default fallback
    
    @staticmethod
    def execute_t2sql(state: RouterState) -> RouterState:
        """Execute T2SQL tool"""
        query = state.get('query', '')
        
        try:
            result = T2SQLTool.execute_query(query)
            formatted_response = T2SQLTool.format_response(query, result)
            
            state['result'] = formatted_response
            state['metadata'] = {
                'tool': 't2sql',
                'success': result.get('success', False),
                'row_count': result.get('row_count', 0)
            }
        except Exception as e:
            logger.error(f"Error in T2SQL execution: {e}")
            state['result'] = f"Error executing query: {str(e)}"
            state['metadata'] = {'tool': 't2sql', 'success': False, 'error': str(e)}
        
        return state
    
    @staticmethod
    def execute_rag(state: RouterState) -> RouterState:
        """Execute Document RAG tool"""
        query = state.get('query', '')
        
        try:
            result = DocumentRAGTool.query_and_answer(query)
            
            if result.get('success'):
                state['result'] = result.get('answer', 'No answer generated')
                state['metadata'] = {
                    'tool': 'rag',
                    'success': True,
                    'sources': result.get('sources', []),
                    'document_count': result.get('document_count', 0)
                }
            else:
                state['result'] = result.get('error', 'Error in RAG query')
                state['metadata'] = {'tool': 'rag', 'success': False}
                
        except Exception as e:
            logger.error(f"Error in RAG execution: {e}")
            state['result'] = f"Error in RAG query: {str(e)}"
            state['metadata'] = {'tool': 'rag', 'success': False, 'error': str(e)}
        
        return state
    
    @classmethod
    def create_graph(cls) -> StateGraph:
        """Create the router agent graph"""
        workflow = StateGraph(RouterState)
        
        # Add nodes
        workflow.add_node("route", cls.route_query)
        workflow.add_node("t2sql", cls.execute_t2sql)
        workflow.add_node("rag", cls.execute_rag)
        
        # Set entry point
        workflow.set_entry_point("route")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "route",
            lambda state: state.get('route', 't2sql'),
            {
                "t2sql": "t2sql",
                "rag": "rag",
                "unknown": "t2sql"  # Default to T2SQL
            }
        )
        
        # End after execution
        workflow.add_edge("t2sql", END)
        workflow.add_edge("rag", END)
        
        return workflow.compile()
    
    @classmethod
    def query(cls, query: str) -> dict:
        """
        Execute a query through the router agent
        
        Args:
            query: Natural language query
            
        Returns:
            Dict with result and metadata
        """
        graph = cls.create_graph()
        
        initial_state = RouterState(
            query=query,
            route="unknown",
            result="",
            metadata={}
        )
        
        result = graph.invoke(initial_state)
        
        return {
            'query': result.get('query'),
            'route': result.get('route'),
            'result': result.get('result'),
            'metadata': result.get('metadata', {})
        }

