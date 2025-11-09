# Lead Nurturing Workflow AI Agent

A comprehensive AI-powered lead nurturing system built with Django Ninja, LangGraph, PostgreSQL, and ChromaDB.

## Architecture

- **Framework**: Django Ninja (REST API)
- **Agent Orchestration**: LangGraph
- **Database**: PostgreSQL
- **Vector Store**: ChromaDB (2 collections: vanna_training, brochure_documents)
- **LLM**: Anthropic Claude (via LangGraph)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **Containerization**: Docker

## Project Structure

```
lead-nurturing-agent/
├── backend/
│   ├── agents/          # LangGraph agents
│   │   ├── router_agent.py      # Routes T2SQL vs Document RAG
│   │   └── tools/               # Agent tools
│   │       ├── t2sql_tool.py   # Text-to-SQL tool
│   │       └── rag_tool.py      # Document RAG tool
│   ├── api/             # Django Ninja API endpoints
│   │   ├── agent.py      # Agent query endpoint
│   │   └── documents.py  # Document ingestion API
│   ├── core/             # Core services
│   │   ├── chromadb_manager.py  # ChromaDB collections manager
│   │   ├── embeddings.py        # Embedding service
│   │   ├── database.py          # Database utilities
│   │   └── vanna_setup.py       # Vanna T2SQL setup
│   ├── models/           # Django models
│   │   ├── lead.py
│   │   ├── campaign.py
│   │   ├── conversation.py
│   │   └── document.py
│   ├── services/        # Business logic
│   │   ├── document_service.py  # Document processing
│   │   └── message_service.py   # Message personalization
│   └── utils/           # Utilities
│       └── excel_importer.py    # CRM data importer
```

## Key Features Implemented

### 1. Database Models
- **Lead**: CRM lead data with all required fields
- **Campaign**: Lead nurturing campaigns
- **CampaignLead**: Many-to-many relationship
- **Conversation**: Customer-AI agent conversations
- **Message**: Individual messages in conversations
- **Document**: Brochure document metadata

### 2. ChromaDB Setup
- Two collections: `vanna_training` and `brochure_documents`
- Embedding service using sentence-transformers
- Collection management utilities

### 3. Text-to-SQL (T2SQL)
- Vanna integration with ChromaDB
- Auto-generated DDL from PostgreSQL schema
- SQL examples for common queries
- Manual training data

### 4. Document RAG
- Semantic search on brochure documents
- LLM-powered answer synthesis
- Project feature extraction

### 5. Router Agent
- Intelligent routing between T2SQL and Document RAG
- Keyword-based and LLM-based routing
- LangGraph workflow orchestration

### 6. Document Ingestion API
- PDF upload endpoint
- Text extraction (pdfplumber + PyPDF2)
- Recursive text chunking
- Embedding and storage in ChromaDB

### 7. Message Personalization
- Hyper-personalized message generation
- Combines CRM data + project features + sales offers
- LLM-powered content generation

### 8. Lead Nurturing Workflow
- LangGraph workflow for campaign execution
- 3-step process: filter leads, generate messages, send messages
- Automatic campaign metrics tracking

### 9. Customer Response Handler
- Intent detection from customer messages
- Goal tracking (property visit, sales call, appointment)
- Automatic conversation management
- RAG-powered question answering

## API Endpoints

### Authentication (Public)
- `POST /api/auth/login` - Login and get JWT token
- `POST /api/auth/register` - Register new user

### Document Ingestion (Protected)
- `POST /api/documents/upload` - Upload and process brochure
- `DELETE /api/documents/{id}` - Delete document

### Agent Query (Protected)
- `POST /api/agent/query` - Submit query to agent (routes to T2SQL or RAG)

### Leads (Protected)
- `POST /api/leads/shortlist` - Shortlist leads based on filter criteria
- `GET /api/leads/` - List all leads (paginated)
- `GET /api/leads/{id}` - Get specific lead

### Campaigns (Protected)
- `POST /api/campaigns/` - Create new campaign
- `GET /api/campaigns/` - List all campaigns
- `GET /api/campaigns/{id}` - Get specific campaign
- `GET /api/campaigns/{id}/metrics` - Get campaign metrics
- `POST /api/campaigns/{id}/add-leads` - Add leads to campaign
- `POST /api/campaigns/{id}/execute` - Execute complete campaign workflow
- `POST /api/campaigns/{id}/send-messages` - Send messages to campaign leads

### Webhook (Public)
- `POST /api/webhook/email` - Receive customer email responses

## Setup Instructions

### Local Development Setup

1. **Clone and Navigate**
```bash
cd lead-nurturing-agent/backend
```

2. **Create Virtual Environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Environment**
```bash
cp ../.env.example ../.env
# Edit .env with your settings:
# - ANTHROPIC_API_KEY (required)
# - Database credentials (PostgreSQL)
# - JWT_SECRET_KEY
```

5. **Setup PostgreSQL Database**
```bash
# Create database
createdb lead_nurturing_db

# Run migrations
python manage.py migrate
```

6. **Create Superuser**
```bash
python manage.py createsuperuser
```

7. **Initialize ChromaDB and Vanna**
```bash
python manage.py shell
```
```python
from core.vanna_setup import VannaSetup
VannaSetup.setup_training_data()
```

8. **Import CRM Leads (Optional)**
```python
from utils.excel_importer import ExcelImporter
ExcelImporter.import_leads('path/to/Mock CRM leads for nurturing.xlsx')
```

9. **Run Server**
```bash
python manage.py runserver
```

10. **Access API Documentation**
- Swagger UI: http://localhost:8000/api/docs
- Admin Panel: http://localhost:8000/admin

## Docker Setup

### Using Docker Compose

```bash
# Start all services (PostgreSQL + Backend)
docker-compose up --build

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Initialize Vanna (in Django shell)
docker-compose exec backend python manage.py shell
>>> from core.vanna_setup import VannaSetup
>>> VannaSetup.setup_training_data()
```

### Access Services
- API: http://localhost:8000/api/docs
- Admin: http://localhost:8000/admin
- PostgreSQL: localhost:5432

## API Usage Examples

### 1. Authentication

```bash
# Register a new user
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "salesuser",
    "email": "sales@example.com",
    "password": "securepass123"
  }'

# Login and get JWT token
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "salesuser",
    "password": "securepass123"
  }'
# Response: {"access_token": "...", "token_type": "bearer", "expires_in": 1800}
```

### 2. Upload Brochure Document

```bash
curl -X POST "http://localhost:8000/api/documents/upload?project_name=Altura" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@/path/to/brochure.pdf"
```

### 3. Shortlist Leads

```bash
curl -X POST "http://localhost:8000/api/leads/shortlist" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_enquired": "Altura",
    "unit_type": ["2 bed", "3 bed"],
    "budget_min": 300000,
    "budget_max": 800000,
    "lead_status": "Not Connected"
  }'
```

### 4. Create Campaign

```bash
curl -X POST "http://localhost:8000/api/campaigns/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Altura Spring Campaign",
    "campaign_project": "Altura",
    "message_channel": "Email",
    "sales_offer_details": "Special 10% discount for early buyers",
    "filter_criteria": {
      "project_enquired": "Altura",
      "unit_type": ["2 bed", "3 bed"],
      "budget_min": 300000
    }
  }'
```

### 5. Execute Campaign

```bash
curl -X POST "http://localhost:8000/api/campaigns/1/execute" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 6. Query Agent

```bash
# T2SQL query
curl -X POST "http://localhost:8000/api/agent/query" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "How many leads have status Not Connected?"}'

# Document RAG query
curl -X POST "http://localhost:8000/api/agent/query" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the facilities and amenities in Altura?"}'
```

## Completed Features

- ✅ JWT Authentication endpoints
- ✅ Lead filtering API with T2SQL
- ✅ Campaign CRUD endpoints
- ✅ Lead Nurturing Workflow (LangGraph)
- ✅ Customer Response Handler Agent
- ✅ Webhook endpoint for customer responses
- ✅ Message personalization service
- ✅ Comprehensive Pytest test suite
- ✅ DeepEval evaluation framework
- ✅ Render deployment configuration
- ✅ Docker containerization

## Next Steps (Optional Enhancements)

- [ ] Email sending service (currently mock)
- [ ] React Frontend
- [ ] Conversation thread viewer API
- [ ] Real-time campaign metrics updates
- [ ] Advanced analytics dashboard

## Environment Variables

See `.env.example` for required environment variables:
- `ANTHROPIC_API_KEY` - Anthropic API key for Claude
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, etc. - PostgreSQL config
- `CHROMA_DB_PATH` - ChromaDB storage path
- `JWT_SECRET_KEY` - JWT authentication secret

## License

MIT

