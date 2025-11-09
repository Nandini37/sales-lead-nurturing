# API Usage Guide

## Base URL
- Local: `http://localhost:8000/api`
- Production: `https://your-app.onrender.com/api`

## Authentication

All protected endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer YOUR_JWT_TOKEN
```

## Endpoints

### Authentication

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "salesuser",
  "email": "sales@example.com",
  "password": "securepass123"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "salesuser",
  "password": "securepass123"
}

Response:
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Documents

#### Upload Brochure
```http
POST /api/documents/upload?project_name=Altura
Authorization: Bearer TOKEN
Content-Type: multipart/form-data

file: [PDF file]
```

#### Delete Document
```http
DELETE /api/documents/{document_id}
Authorization: Bearer TOKEN
```

### Leads

#### Shortlist Leads
```http
POST /api/leads/shortlist
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "project_enquired": "Altura",
  "unit_type": ["2 bed", "3 bed"],
  "budget_min": 300000,
  "budget_max": 800000,
  "lead_status": "Not Connected",
  "last_conversation_date_from": "2023-01-01",
  "last_conversation_date_to": "2024-12-31"
}

Note: At least 2 filter criteria required
```

#### List Leads
```http
GET /api/leads/?limit=50&offset=0
Authorization: Bearer TOKEN
```

#### Get Lead
```http
GET /api/leads/{lead_id}
Authorization: Bearer TOKEN
```

### Campaigns

#### Create Campaign
```http
POST /api/campaigns/
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "name": "Altura Spring Campaign",
  "description": "Campaign for Altura project",
  "campaign_project": "Altura",
  "message_channel": "Email",
  "sales_offer_details": "Special discount available",
  "filter_criteria": {
    "project_enquired": "Altura",
    "unit_type": ["2 bed"],
    "budget_min": 300000
  }
}
```

#### List Campaigns
```http
GET /api/campaigns/
Authorization: Bearer TOKEN
```

#### Get Campaign
```http
GET /api/campaigns/{campaign_id}
Authorization: Bearer TOKEN
```

#### Get Campaign Metrics
```http
GET /api/campaigns/{campaign_id}/metrics
Authorization: Bearer TOKEN

Response:
{
  "leads_shortlisted": 25,
  "messages_sent": 25,
  "unique_leads_responded": 5,
  "unique_leads_goal_achieved": 2
}
```

#### Execute Campaign
```http
POST /api/campaigns/{campaign_id}/execute
Authorization: Bearer TOKEN

This triggers the complete lead nurturing workflow:
1. Filter leads based on criteria
2. Generate personalized messages
3. Send messages to leads
```

#### Add Leads to Campaign
```http
POST /api/campaigns/{campaign_id}/add-leads
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "lead_ids": [1, 2, 3, 4, 5]
}
```

### Agent Query

#### Submit Query
```http
POST /api/agent/query
Authorization: Bearer TOKEN
Content-Type: application/json

{
  "query": "How many leads are in the database?"
}

Response:
{
  "status": "success",
  "data": {
    "query": "How many leads are in the database?",
    "route": "t2sql",
    "result": "The answer is: 150",
    "metadata": {
      "tool": "t2sql",
      "success": true,
      "row_count": 1
    }
  }
}
```

### Webhook

#### Email Webhook (Customer Response)
```http
POST /api/webhook/email
Content-Type: application/json

{
  "from_email": "customer@example.com",
  "to_email": "campaign@example.com",
  "subject": "Re: Altura Property",
  "body": "I would like to schedule a property visit",
  "conversation_id": 1,
  "campaign_id": 1,
  "lead_id": 1
}
```

## Error Responses

All error responses follow this format:
```json
{
  "status": "error",
  "message": "Error description",
  "data": null
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized (missing/invalid JWT)
- `404` - Not Found
- `500` - Internal Server Error

## Swagger Documentation

Interactive API documentation available at:
- `/api/docs` - Swagger UI
- `/api/openapi.json` - OpenAPI schema

