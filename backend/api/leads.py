"""
Lead filtering and management API endpoints
"""
from ninja import Router
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import date
from agents.tools.t2sql_tool import T2SQLTool
from models.lead import Lead
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["leads"])


class LeadFilterRequest(BaseModel):
    project_enquired: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    unit_type: Optional[List[str]] = None
    lead_status: Optional[str] = None
    last_conversation_date_from: Optional[date] = None
    last_conversation_date_to: Optional[date] = None


class LeadResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    project_enquired: Optional[str]
    budget: Optional[float]
    unit_type: Optional[str]
    lead_status: str
    last_conversation_date: Optional[date]
    last_conversation_summary: Optional[str]


@router.post("/shortlist", response=Dict)
def shortlist_leads(request, filters: LeadFilterRequest):
    """
    Shortlist leads based on filter criteria
    
    Requirements:
    - At least 2 of the 5 filter fields must be provided
    """
    # Count provided filters
    filter_count = sum([
        filters.project_enquired is not None,
        filters.budget_min is not None or filters.budget_max is not None,
        filters.unit_type is not None and len(filters.unit_type) > 0,
        filters.lead_status is not None,
        filters.last_conversation_date_from is not None or filters.last_conversation_date_to is not None
    ])
    
    if filter_count < 2:
        from django.http import JsonResponse
        return JsonResponse(
            {
                "status": "error",
                "message": "At least 2 filter criteria must be provided",
                "data": None
            },
            status=400
        )
    
    try:
        # Use Django ORM for filtering (works with both SQLite and PostgreSQL)
        queryset = Lead.objects.all()
        
        if filters.project_enquired:
            queryset = queryset.filter(project_enquired=filters.project_enquired)
        
        if filters.budget_min or filters.budget_max:
            if filters.budget_min and filters.budget_max:
                queryset = queryset.filter(budget__gte=filters.budget_min, budget__lte=filters.budget_max)
            elif filters.budget_min:
                queryset = queryset.filter(budget__gte=filters.budget_min)
            elif filters.budget_max:
                queryset = queryset.filter(budget__lte=filters.budget_max)
        
        if filters.unit_type and len(filters.unit_type) > 0:
            queryset = queryset.filter(unit_type__in=filters.unit_type)
        
        if filters.lead_status:
            queryset = queryset.filter(lead_status=filters.lead_status)
        
        if filters.last_conversation_date_from or filters.last_conversation_date_to:
            if filters.last_conversation_date_from and filters.last_conversation_date_to:
                queryset = queryset.filter(
                    last_conversation_date__gte=filters.last_conversation_date_from,
                    last_conversation_date__lte=filters.last_conversation_date_to
                )
            elif filters.last_conversation_date_from:
                queryset = queryset.filter(last_conversation_date__gte=filters.last_conversation_date_from)
            elif filters.last_conversation_date_to:
                queryset = queryset.filter(last_conversation_date__lte=filters.last_conversation_date_to)
        
        # Convert to list of dicts
        leads_data = []
        for lead in queryset:
            leads_data.append({
                'id': lead.id,
                'name': lead.name,
                'email': lead.email,
                'phone': lead.phone,
                'project_enquired': lead.project_enquired,
                'budget': float(lead.budget) if lead.budget else None,
                'unit_type': lead.unit_type,
                'lead_status': lead.lead_status,
                'last_conversation_date': lead.last_conversation_date.isoformat() if lead.last_conversation_date else None,
                'last_conversation_summary': lead.last_conversation_summary
            })
        
        return {
            "status": "success",
            "message": f"Found {len(leads_data)} leads matching criteria",
            "data": {
                "count": len(leads_data),
                "leads": leads_data
            }
        }
        
    except Exception as e:
        logger.error(f"Error in lead shortlisting: {e}")
        from django.http import JsonResponse
        return JsonResponse(
            {
                "status": "error",
                "message": str(e),
                "data": None
            },
            status=500
        )


@router.get("/", response=List[LeadResponse])
def list_leads(request, limit: int = 50, offset: int = 0):
    """List all leads with pagination"""
    try:
        leads = Lead.objects.all()[offset:offset+limit]
        return [
            LeadResponse(
                id=lead.id,
                name=lead.name,
                email=lead.email,
                phone=lead.phone,
                project_enquired=lead.project_enquired,
                budget=float(lead.budget) if lead.budget else None,
                unit_type=lead.unit_type,
                lead_status=lead.lead_status,
                last_conversation_date=lead.last_conversation_date,
                last_conversation_summary=lead.last_conversation_summary
            )
            for lead in leads
        ]
    except Exception as e:
        logger.error(f"Error listing leads: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.get("/{lead_id}", response=LeadResponse)
def get_lead(request, lead_id: int):
    """Get a specific lead by ID"""
    try:
        lead = Lead.objects.get(id=lead_id)
        return LeadResponse(
            id=lead.id,
            name=lead.name,
            email=lead.email,
            phone=lead.phone,
            project_enquired=lead.project_enquired,
            budget=float(lead.budget) if lead.budget else None,
            unit_type=lead.unit_type,
            lead_status=lead.lead_status,
            last_conversation_date=lead.last_conversation_date,
            last_conversation_summary=lead.last_conversation_summary
        )
    except Lead.DoesNotExist:
        return {
            "status": "error",
            "message": "Lead not found"
        }, 404
    except Exception as e:
        logger.error(f"Error getting lead: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500

