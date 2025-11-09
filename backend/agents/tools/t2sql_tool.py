"""
T2SQL Tool using Vanna for Text-to-SQL conversion
"""
from core.vanna_setup import VannaSetup
from core.chromadb_manager import ChromaDBManager
from core.database import DatabaseManager
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class T2SQLTool:
    """Tool for converting natural language to SQL and executing queries"""
    
    @staticmethod
    def generate_sql(question: str) -> Dict[str, Any]:
        """
        Generate SQL query from natural language question
        
        Args:
            question: Natural language question
            
        Returns:
            Dict with sql, confidence, and explanation
        """
        try:
            # Query ChromaDB for similar examples
            similar_examples = ChromaDBManager.query_vanna_collection(
                query_text=question,
                n_results=3
            )
            
            # Extract SQL examples from similar queries
            sql_examples = []
            for doc in similar_examples.get('documents', [[]])[0]:
                if 'SQL:' in doc:
                    sql_part = doc.split('SQL:')[1].strip()
                    sql_examples.append(sql_part)
            
            # Use Vanna to generate SQL
            # Note: This is a simplified implementation
            # In production, you'd use Vanna's full API
            vanna_model = VannaSetup.get_vanna_model()
            
            # For now, we'll use a pattern-matching approach with the examples
            # In a real implementation, you'd call vanna_model.generate_sql(question)
            sql = T2SQLTool._generate_sql_from_examples(question, sql_examples)
            
            return {
                'sql': sql,
                'confidence': 0.8,  # Placeholder
                'explanation': f'Generated SQL for: {question}',
                'similar_examples': sql_examples[:2]
            }
            
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            return {
                'sql': None,
                'confidence': 0.0,
                'error': str(e)
            }
    
    @staticmethod
    def execute_query(question: str, sql: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute a SQL query (generate if not provided)
        
        Args:
            question: Natural language question
            sql: Optional pre-generated SQL query
            
        Returns:
            Dict with results, sql used, and metadata
        """
        try:
            # Generate SQL if not provided
            if sql is None:
                sql_result = T2SQLTool.generate_sql(question)
                sql = sql_result.get('sql')
                
                if sql is None:
                    return {
                        'success': False,
                        'error': 'Could not generate SQL query',
                        'details': sql_result
                    }
            
            # Execute SQL query
            results = DatabaseManager.execute_raw_query(sql)
            
            return {
                'success': True,
                'sql': sql,
                'results': results,
                'row_count': len(results),
                'question': question
            }
            
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {
                'success': False,
                'error': str(e),
                'sql': sql,
                'question': question
            }
    
    @staticmethod
    def _generate_sql_from_examples(question: str, examples: list) -> str:
        """
        Simple pattern-matching SQL generation from examples
        This is a placeholder - in production, use Vanna's full API
        """
        question_lower = question.lower()
        
        # Pattern matching for common queries
        if 'count' in question_lower or 'how many' in question_lower:
            if 'lead' in question_lower:
                return "SELECT COUNT(*) as total FROM leads;"
            elif 'campaign' in question_lower:
                return "SELECT COUNT(*) as total FROM campaigns;"
        
        if 'show' in question_lower or 'list' in question_lower or 'get' in question_lower:
            if 'not connected' in question_lower:
                return "SELECT * FROM leads WHERE lead_status = 'Not Connected' LIMIT 10;"
            elif 'connected' in question_lower:
                return "SELECT * FROM leads WHERE lead_status = 'Connected' LIMIT 10;"
        
        if 'project' in question_lower and 'enquired' in question_lower:
            # Extract project name if possible
            for project in ['Altura', 'Beachgate', 'Damac', 'DLF', 'Godrej', 'Lumina', 'Sobha']:
                if project.lower() in question_lower:
                    return f"SELECT * FROM leads WHERE project_enquired = '{project}' LIMIT 10;"
            return "SELECT * FROM leads WHERE project_enquired IS NOT NULL LIMIT 10;"
        
        if 'budget' in question_lower:
            if 'between' in question_lower or 'range' in question_lower:
                # Try to extract numbers
                import re
                numbers = re.findall(r'\d+', question)
                if len(numbers) >= 2:
                    return f"SELECT * FROM leads WHERE budget BETWEEN {numbers[0]} AND {numbers[1]};"
            return "SELECT * FROM leads WHERE budget IS NOT NULL ORDER BY budget DESC LIMIT 10;"
        
        if 'unit type' in question_lower or 'unit_type' in question_lower:
            return "SELECT unit_type, COUNT(*) as count FROM leads WHERE unit_type IS NOT NULL GROUP BY unit_type;"
        
        # Default query
        if examples:
            return examples[0]
        
        return "SELECT * FROM leads LIMIT 10;"
    
    @staticmethod
    def format_response(question: str, query_result: Dict[str, Any]) -> str:
        """
        Format query results into natural language response
        
        Args:
            question: Original question
            query_result: Result from execute_query
            
        Returns:
            Natural language response
        """
        if not query_result.get('success'):
            return f"I couldn't execute that query. Error: {query_result.get('error', 'Unknown error')}"
        
        results = query_result.get('results', [])
        row_count = query_result.get('row_count', 0)
        
        if row_count == 0:
            return f"I found no results for your query: {question}"
        
        # Format based on query type
        if row_count == 1 and len(results[0]) == 1:
            # Single value result (e.g., COUNT)
            value = list(results[0].values())[0]
            return f"The answer is: {value}"
        
        if row_count <= 5:
            # Small result set - show all
            response = f"I found {row_count} result(s):\n\n"
            for i, row in enumerate(results, 1):
                response += f"{i}. {', '.join([f'{k}: {v}' for k, v in row.items()])}\n"
            return response
        
        # Large result set - show summary
        response = f"I found {row_count} results. Here are the first 5:\n\n"
        for i, row in enumerate(results[:5], 1):
            response += f"{i}. {', '.join([f'{k}: {v}' for k, v in row.items()])}\n"
        response += f"\n... and {row_count - 5} more results."
        return response

