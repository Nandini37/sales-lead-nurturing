"""
Document RAG Tool for semantic search on brochure documents
"""
from core.chromadb_manager import ChromaDBManager
from django.conf import settings
import logging
from typing import Dict, Any, Optional, List
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)


class DocumentRAGTool:
    """Tool for retrieving information from brochure documents using RAG"""
    
    _llm = None
    
    @classmethod
    def get_llm(cls):
        """Get or initialize LLM for synthesis"""
        if cls._llm is None:
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', '')
            if not api_key:
                logger.warning("ANTHROPIC_API_KEY not set, RAG synthesis may fail")
            cls._llm = ChatAnthropic(
                model="claude-3-sonnet-20240229",
                temperature=0.3,
                api_key=api_key
            )
        return cls._llm
    
    @staticmethod
    def search_documents(
        query: str,
        project_name: Optional[str] = None,
        n_results: int = 5
    ) -> Dict[str, Any]:
        """
        Search brochure documents using semantic search
        
        Args:
            query: Search query
            project_name: Optional project name filter
            n_results: Number of results to return
            
        Returns:
            Dict with documents, metadatas, and distances
        """
        try:
            # Build filter if project name provided
            filter_metadata = None
            if project_name:
                filter_metadata = {"project_name": project_name}
            
            # Query ChromaDB
            results = ChromaDBManager.query_brochure_collection(
                query_text=query,
                n_results=n_results,
                filter_metadata=filter_metadata
            )
            
            return {
                'success': True,
                'query': query,
                'documents': results.get('documents', [[]])[0] if results.get('documents') else [],
                'metadatas': results.get('metadatas', [[]])[0] if results.get('metadatas') else [],
                'distances': results.get('distances', [[]])[0] if results.get('distances') else [],
                'ids': results.get('ids', [[]])[0] if results.get('ids') else [],
                'count': len(results.get('documents', [[]])[0]) if results.get('documents') else 0
            }
            
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return {
                'success': False,
                'error': str(e),
                'query': query
            }
    
    @staticmethod
    def synthesize_answer(
        query: str,
        context_documents: List[str],
        project_name: Optional[str] = None
    ) -> str:
        """
        Synthesize an answer from retrieved documents using LLM
        
        Args:
            query: Original question
            context_documents: List of retrieved document chunks
            project_name: Optional project name for context
            
        Returns:
            Natural language answer
        """
        try:
            if not context_documents:
                return f"I couldn't find any relevant information about '{query}' in the brochure documents."
            
            # Build prompt
            context = "\n\n".join([
                f"[Document {i+1}]\n{doc}" 
                for i, doc in enumerate(context_documents)
            ])
            
            prompt_template = ChatPromptTemplate.from_messages([
                ("system", """You are a helpful real estate assistant. Answer questions about property projects 
                based on the provided brochure documents. Be accurate, concise, and helpful. 
                If the information is not in the documents, say so clearly."""),
                ("human", """Based on the following brochure documents, answer this question: {query}

Context from brochures:
{context}

Please provide a clear and helpful answer based only on the information in the documents above.""")
            ])
            
            llm = DocumentRAGTool.get_llm()
            chain = prompt_template | llm
            
            response = chain.invoke({
                "query": query,
                "context": context
            })
            
            return response.content if hasattr(response, 'content') else str(response)
            
        except Exception as e:
            logger.error(f"Error synthesizing answer: {e}")
            # Fallback: return first document if LLM fails
            if context_documents:
                return f"Based on the brochure information: {context_documents[0][:500]}..."
            return f"I encountered an error while generating an answer: {str(e)}"
    
    @staticmethod
    def query_and_answer(
        query: str,
        project_name: Optional[str] = None,
        n_results: int = 5
    ) -> Dict[str, Any]:
        """
        Complete RAG pipeline: search + synthesize
        
        Args:
            query: Question to answer
            project_name: Optional project name filter
            n_results: Number of documents to retrieve
            
        Returns:
            Dict with answer, source documents, and metadata
        """
        # Step 1: Search documents
        search_results = DocumentRAGTool.search_documents(
            query=query,
            project_name=project_name,
            n_results=n_results
        )
        
        if not search_results.get('success'):
            return {
                'success': False,
                'error': search_results.get('error'),
                'query': query
            }
        
        documents = search_results.get('documents', [])
        
        if not documents:
            return {
                'success': True,
                'answer': f"I couldn't find any information about '{query}' in the brochure documents.",
                'sources': [],
                'query': query
            }
        
        # Step 2: Synthesize answer
        answer = DocumentRAGTool.synthesize_answer(
            query=query,
            context_documents=documents,
            project_name=project_name
        )
        
        # Prepare source metadata
        sources = []
        metadatas = search_results.get('metadatas', [])
        for i, metadata in enumerate(metadatas):
            sources.append({
                'document_id': search_results.get('ids', [])[i] if i < len(search_results.get('ids', [])) else None,
                'project_name': metadata.get('project_name') if metadata else None,
                'chunk_index': metadata.get('chunk_index') if metadata else None,
                'distance': search_results.get('distances', [])[i] if i < len(search_results.get('distances', [])) else None
            })
        
        return {
            'success': True,
            'answer': answer,
            'sources': sources,
            'query': query,
            'document_count': len(documents)
        }
    
    @staticmethod
    def get_project_features(project_name: str) -> str:
        """
        Get key features of a project from brochure documents
        
        Args:
            project_name: Name of the project
            
        Returns:
            Formatted string with project features
        """
        # Search for project information
        queries = [
            f"What are the key features of {project_name}?",
            f"What amenities does {project_name} offer?",
            f"What are the unit types available in {project_name}?",
            f"What is the location and connectivity of {project_name}?"
        ]
        
        all_features = []
        for query in queries:
            result = DocumentRAGTool.query_and_answer(
                query=query,
                project_name=project_name,
                n_results=3
            )
            if result.get('success') and result.get('answer'):
                all_features.append(result['answer'])
        
        if all_features:
            return "\n\n".join(all_features)
        
        return f"Limited information available about {project_name} in the brochure documents."

