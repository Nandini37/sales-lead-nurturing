"""
Campaign management API endpoints
"""
from ninja import Router
from pydantic import BaseModel
from typing import Dict, List, Optional
from models.campaign import Campaign, CampaignLead
from models.lead import Lead
from services.message_service import MessageService
from agents.lead_nurturing_agent import LeadNurturingAgent
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["campaigns"])


class CampaignCreateRequest(BaseModel):
    name: str
    description: Optional[str] = None
    campaign_project: str
    message_channel: str = "Email"
    sales_offer_details: Optional[str] = None
    filter_criteria: Optional[dict] = None


class CampaignResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    campaign_project: str
    message_channel: str
    sales_offer_details: Optional[str]
    status: str
    leads_shortlisted_count: int
    messages_sent_count: int
    responses_received_count: int
    goals_achieved_count: int
    created_at: str


class CampaignMetricsResponse(BaseModel):
    leads_shortlisted: int
    messages_sent: int
    unique_leads_responded: int
    unique_leads_goal_achieved: int


class AddLeadsRequest(BaseModel):
    lead_ids: List[int]


@router.post("/", response=Dict)
def create_campaign(request, campaign_data: CampaignCreateRequest):
    """Create a new campaign"""
    try:
        user = request.auth  # From JWTAuth middleware
        
        campaign = Campaign.objects.create(
            name=campaign_data.name,
            description=campaign_data.description,
            campaign_project=campaign_data.campaign_project,
            message_channel=campaign_data.message_channel,
            sales_offer_details=campaign_data.sales_offer_details,
            filter_criteria=campaign_data.filter_criteria or {},
            created_by=user
        )
        
        return {
            "status": "success",
            "message": "Campaign created successfully",
            "data": {
                "campaign_id": campaign.id,
                "name": campaign.name
            }
        }
        
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        from django.http import JsonResponse
        return JsonResponse(
            {
                "status": "error",
                "message": str(e),
                "data": None
            },
            status=500
        )


@router.get("/", response=List[CampaignResponse])
def list_campaigns(request):
    """List all campaigns"""
    try:
        campaigns = Campaign.objects.all().order_by('-created_at')
        return [
            CampaignResponse(
                id=campaign.id,
                name=campaign.name,
                description=campaign.description,
                campaign_project=campaign.campaign_project,
                message_channel=campaign.message_channel,
                sales_offer_details=campaign.sales_offer_details,
                status=campaign.status,
                leads_shortlisted_count=campaign.leads_shortlisted_count,
                messages_sent_count=campaign.messages_sent_count,
                responses_received_count=campaign.responses_received_count,
                goals_achieved_count=campaign.goals_achieved_count,
                created_at=campaign.created_at.isoformat()
            )
            for campaign in campaigns
        ]
    except Exception as e:
        logger.error(f"Error listing campaigns: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.get("/{campaign_id}", response=CampaignResponse)
def get_campaign(request, campaign_id: int):
    """Get a specific campaign"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        return CampaignResponse(
            id=campaign.id,
            name=campaign.name,
            description=campaign.description,
            campaign_project=campaign.campaign_project,
            message_channel=campaign.message_channel,
            sales_offer_details=campaign.sales_offer_details,
            status=campaign.status,
            leads_shortlisted_count=campaign.leads_shortlisted_count,
            messages_sent_count=campaign.messages_sent_count,
            responses_received_count=campaign.responses_received_count,
            goals_achieved_count=campaign.goals_achieved_count,
            created_at=campaign.created_at.isoformat()
        )
    except Campaign.DoesNotExist:
        return {
            "status": "error",
            "message": "Campaign not found"
        }, 404
    except Exception as e:
        logger.error(f"Error getting campaign: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.get("/{campaign_id}/metrics", response=CampaignMetricsResponse)
def get_campaign_metrics(request, campaign_id: int):
    """Get campaign metrics"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        
        # Calculate unique leads responded
        unique_responded = CampaignLead.objects.filter(
            campaign=campaign,
            responded=True
        ).values('lead').distinct().count()
        
        # Calculate unique leads with goal achieved
        unique_goal_achieved = CampaignLead.objects.filter(
            campaign=campaign,
            goal_achieved=True
        ).values('lead').distinct().count()
        
        return CampaignMetricsResponse(
            leads_shortlisted=campaign.leads_shortlisted_count,
            messages_sent=campaign.messages_sent_count,
            unique_leads_responded=unique_responded,
            unique_leads_goal_achieved=unique_goal_achieved
        )
        
    except Campaign.DoesNotExist:
        return {
            "status": "error",
            "message": "Campaign not found"
        }, 404
    except Exception as e:
        logger.error(f"Error getting campaign metrics: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.post("/{campaign_id}/add-leads", response=Dict)
def add_leads_to_campaign(request, campaign_id: int, body: AddLeadsRequest):
    """Add leads to a campaign"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        added_count = 0
        
        for lead_id in body.lead_ids:
            try:
                lead = Lead.objects.get(id=lead_id)
                campaign_lead, created = CampaignLead.objects.get_or_create(
                    campaign=campaign,
                    lead=lead
                )
                if created:
                    added_count += 1
            except Lead.DoesNotExist:
                continue
        
        campaign.leads_shortlisted_count = CampaignLead.objects.filter(
            campaign=campaign
        ).count()
        campaign.save()
        
        return {
            "status": "success",
            "message": f"Added {added_count} leads to campaign",
            "data": {
                "added_count": added_count,
                "total_leads": campaign.leads_shortlisted_count
            }
        }
        
    except Campaign.DoesNotExist:
        return {
            "status": "error",
            "message": "Campaign not found"
        }, 404
    except Exception as e:
        logger.error(f"Error adding leads to campaign: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.post("/{campaign_id}/execute", response=Dict)
def execute_campaign(request, campaign_id: int):
    """Execute complete lead nurturing campaign workflow"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        
        # Update campaign status
        campaign.status = 'active'
        campaign.started_at = timezone.now()
        campaign.save()
        
        # Execute workflow
        result = LeadNurturingAgent.execute_campaign(campaign_id)
        
        if result.get('success'):
            campaign.status = 'completed'
            campaign.completed_at = timezone.now()
            campaign.save()
            
            return {
                "status": "success",
                "message": "Campaign executed successfully",
                "data": {
                    "leads_count": result.get('leads_count', 0),
                    "messages_count": result.get('messages_count', 0)
                }
            }
        else:
            campaign.status = 'paused'
            campaign.save()
            
            return {
                "status": "error",
                "message": result.get('error', 'Campaign execution failed'),
                "data": None
            }, 500
        
    except Campaign.DoesNotExist:
        return {
            "status": "error",
            "message": "Campaign not found"
        }, 404
    except Exception as e:
        logger.error(f"Error executing campaign: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500


@router.post("/{campaign_id}/send-messages", response=Dict)
def send_campaign_messages(request, campaign_id: int):
    """Send personalized messages to all campaign leads"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        campaign_leads = CampaignLead.objects.filter(
            campaign=campaign,
            message_sent=False
        )
        
        sent_count = 0
        errors = []
        
        for campaign_lead in campaign_leads:
            try:
                # Generate personalized message
                message = MessageService.generate_personalized_message(
                    lead=campaign_lead.lead,
                    campaign_project=campaign.campaign_project,
                    sales_offer=campaign.sales_offer_details
                )
                
                # TODO: Send email (mock for now)
                # For now, just mark as sent
                campaign_lead.message_sent = True
                campaign_lead.message_sent_at = timezone.now()
                campaign_lead.save()
                
                sent_count += 1
                
            except Exception as e:
                logger.error(f"Error sending message to lead {campaign_lead.lead.id}: {e}")
                errors.append(str(e))
        
        # Update campaign metrics
        campaign.messages_sent_count += sent_count
        campaign.save()
        
        return {
            "status": "success",
            "message": f"Sent {sent_count} messages",
            "data": {
                "sent_count": sent_count,
                "errors": errors if errors else None
            }
        }
        
    except Campaign.DoesNotExist:
        return {
            "status": "error",
            "message": "Campaign not found"
        }, 404
    except Exception as e:
        logger.error(f"Error sending campaign messages: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500

