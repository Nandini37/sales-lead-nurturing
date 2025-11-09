"""
Database connection utilities for PostgreSQL
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from django.conf import settings
from django.db import connection
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Utility class for database operations"""
    
    @staticmethod
    def get_connection():
        """Get a raw PostgreSQL connection"""
        db_config = settings.DATABASES['default']
        return psycopg2.connect(
            host=db_config['HOST'],
            port=db_config['PORT'],
            database=db_config['NAME'],
            user=db_config['USER'],
            password=db_config['PASSWORD']
        )
    
    @staticmethod
    def execute_query(query: str, params: tuple = None) -> list:
        """
        Execute a SQL query and return results as list of dicts
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            List of dictionaries (one per row)
        """
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            columns = [col[0] for col in cursor.description]
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            return results
    
    @staticmethod
    def execute_raw_query(query: str, params: tuple = None) -> list:
        """
        Execute a raw SQL query using psycopg2 (for Vanna)
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            List of dictionaries (one per row)
        """
        conn = DatabaseManager.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
        finally:
            conn.close()
    
    @staticmethod
    def get_table_schema(table_name: str) -> str:
        """
        Get DDL for a table
        
        Args:
            table_name: Name of the table
            
        Returns:
            DDL string
        """
        query = """
        SELECT 
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position;
        """
        
        results = DatabaseManager.execute_query(query, (table_name,))
        
        if not results:
            return ""
        
        ddl_parts = [f"CREATE TABLE {table_name} ("]
        columns = []
        for col in results:
            col_def = f"    {col['column_name']} {col['data_type']}"
            if col['character_maximum_length']:
                col_def += f"({col['character_maximum_length']})"
            if col['is_nullable'] == 'NO':
                col_def += " NOT NULL"
            if col['column_default']:
                col_def += f" DEFAULT {col['column_default']}"
            columns.append(col_def)
        
        ddl_parts.append(",\n".join(columns))
        ddl_parts.append(");")
        
        return "\n".join(ddl_parts)

