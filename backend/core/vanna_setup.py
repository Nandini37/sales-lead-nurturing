"""
Vanna setup and training data management
"""
import vanna as vn
from core.chromadb_manager import ChromaDBManager
from core.database import DatabaseManager
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class VannaSetup:
    """Setup and configure Vanna for Text-to-SQL"""
    
    _vanna_model = None
    
    @classmethod
    def get_vanna_model(cls):
        """Get or initialize Vanna model"""
        if cls._vanna_model is None:
            logger.info("Initializing Vanna model with ChromaDB")
            
            # Initialize Vanna with ChromaDB
            vn.set_api_key(settings.ANTHROPIC_API_KEY)
            vn.set_model('anthropic/claude-3-sonnet')
            
            # Use ChromaDB as vector store
            # Vanna will use the vanna_training collection
            cls._vanna_model = vn.VannaDefault(
                model=vn.get_model(),
                vanna_api_key=vn.get_api_key(),
                vanna_url=vn.get_vanna_url()
            )
            
            # Configure ChromaDB connection
            # Note: Vanna's ChromaDB integration may need custom implementation
            # For now, we'll use Vanna's built-in vector store and sync with our ChromaDB
            
            logger.info("Vanna model initialized")
        
        return cls._vanna_model
    
    @classmethod
    def setup_training_data(cls):
        """Setup training data: DDL, SQL examples, and documentation"""
        logger.info("Setting up Vanna training data")
        
        # 1. Auto-generate DDL from PostgreSQL schema
        cls._add_ddl_training_data()
        
        # 2. Auto-generate SQL examples
        cls._add_sql_examples()
        
        # 3. Add manual training data
        cls._add_manual_training_data()
        
        logger.info("Vanna training data setup completed")
    
    @classmethod
    def _add_ddl_training_data(cls):
        """Add DDL statements for all tables"""
        logger.info("Adding DDL training data")
        
        # Get DDL for all tables
        tables = ['leads', 'campaigns', 'campaign_leads', 'conversations', 'messages', 'documents']
        
        ddl_statements = []
        for table in tables:
            try:
                ddl = DatabaseManager.get_table_schema(table)
                if ddl:
                    ddl_statements.append(ddl)
                    logger.info(f"Generated DDL for table: {table}")
            except Exception as e:
                logger.warning(f"Could not generate DDL for {table}: {e}")
        
        # Add to ChromaDB
        if ddl_statements:
            ids = [f"ddl_{i}" for i in range(len(ddl_statements))]
            metadatas = [{"type": "ddl", "table": tables[i] if i < len(tables) else "unknown"} 
                        for i in range(len(ddl_statements))]
            
            ChromaDBManager.add_to_vanna_collection(
                documents=ddl_statements,
                metadatas=metadatas,
                ids=ids
            )
    
    @classmethod
    def _add_sql_examples(cls):
        """Add SQL examples for common queries"""
        logger.info("Adding SQL examples")
        
        sql_examples = [
            {
                "sql": "SELECT * FROM leads WHERE lead_status = 'Not Connected' LIMIT 10;",
                "question": "Show me all leads that are not connected"
            },
            {
                "sql": "SELECT COUNT(*) as total_leads FROM leads;",
                "question": "How many leads are in the database?"
            },
            {
                "sql": "SELECT * FROM leads WHERE project_enquired = 'Altura' AND budget > 500000;",
                "question": "Find leads who enquired about Altura with budget greater than 500000"
            },
            {
                "sql": "SELECT unit_type, COUNT(*) as count FROM leads GROUP BY unit_type;",
                "question": "Count leads by unit type"
            },
            {
                "sql": "SELECT * FROM leads WHERE last_conversation_date BETWEEN '2023-01-01' AND '2024-12-31';",
                "question": "Get leads with conversations between 2023 and 2024"
            },
            {
                "sql": "SELECT * FROM leads WHERE lead_status IN ('Connected', 'Visit scheduled') ORDER BY last_conversation_date DESC;",
                "question": "Show connected leads and scheduled visits ordered by last conversation"
            },
            {
                "sql": "SELECT project_enquired, COUNT(*) as count FROM leads WHERE project_enquired IS NOT NULL GROUP BY project_enquired;",
                "question": "Count leads by project enquired"
            },
            {
                "sql": "SELECT * FROM leads WHERE budget BETWEEN 300000 AND 800000 AND unit_type = '2 bed';",
                "question": "Find 2 bed leads with budget between 300k and 800k"
            },
            {
                "sql": "SELECT name, email, project_enquired, budget FROM leads WHERE lead_status = 'Not Connected' ORDER BY created_at DESC LIMIT 20;",
                "question": "Get the 20 most recent unconnected leads with their details"
            },
            {
                "sql": "SELECT * FROM campaigns WHERE status = 'active';",
                "question": "Show all active campaigns"
            },
        ]
        
        # Format as training documents
        training_docs = []
        metadatas = []
        ids = []
        
        for i, example in enumerate(sql_examples):
            doc = f"Question: {example['question']}\nSQL: {example['sql']}"
            training_docs.append(doc)
            metadatas.append({"type": "sql_example", "question": example['question']})
            ids.append(f"sql_example_{i}")
        
        ChromaDBManager.add_to_vanna_collection(
            documents=training_docs,
            metadatas=metadatas,
            ids=ids
        )
    
    @classmethod
    def _add_manual_training_data(cls):
        """Add manually curated training data"""
        logger.info("Adding manual training data")
        
        documentation = [
            "The leads table contains customer lead information from the CRM system.",
            "Each lead has a name, email, phone, project_enquired, budget, unit_type, and lead_status.",
            "The lead_status can be: Not Connected, Connected, Visit scheduled, Visit done not purchased, Purchased, Not interested.",
            "The unit_type options are: studio, 1 bed, 2 bed, 2 bed w study, 3 bed, 4 bed, Duplex, Penthouse.",
            "The project_enquired field indicates which project the lead previously enquired about.",
            "The budget field stores the lead's budget in the local currency.",
            "The last_conversation_date and last_conversation_summary track the most recent interaction with the lead.",
            "Campaigns are created to nurture leads and convert them to property visits.",
            "Campaigns have a campaign_project which is the target project being marketed.",
            "CampaignLeads links campaigns to leads in a many-to-many relationship.",
            "Conversations track the message threads between AI agent and customers.",
            "Messages store individual messages in a conversation with sender_type (customer or agent).",
        ]
        
        metadatas = [{"type": "documentation"} for _ in documentation]
        ids = [f"doc_{i}" for i in range(len(documentation))]
        
        ChromaDBManager.add_to_vanna_collection(
            documents=documentation,
            metadatas=metadatas,
            ids=ids
        )
    
    @classmethod
    def train_vanna(cls, question: str, sql: str):
        """
        Add a new training example to Vanna
        
        Args:
            question: Natural language question
            sql: Corresponding SQL query
        """
        training_doc = f"Question: {question}\nSQL: {sql}"
        
        ChromaDBManager.add_to_vanna_collection(
            documents=[training_doc],
            metadatas=[{"type": "sql_example", "question": question}],
            ids=[f"sql_example_{hash(question)}"]
        )
        
        logger.info(f"Added training example: {question}")

