"""
Webhook endpoint for receiving customer email responses (mock)
"""
from ninja import Router
from pydantic import BaseModel
from typing import Dict, Optional
from models.conversation import Conversation
from agents.response_handler_agent import ResponseHandlerAgent
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["webhook"])


class EmailWebhookRequest(BaseModel):
    from_email: str
    to_email: str
    subject: str
    body: str
    conversation_id: Optional[int] = None
    campaign_id: Optional[int] = None
    lead_id: Optional[int] = None


@router.post("/email", response=Dict)
def email_webhook(request, email_data: EmailWebhookRequest):
    """
    Receive email webhook (mock implementation)
    
    In production, this would be called by an email service
    when a customer replies to a campaign email.
    """
    try:
        # Find or create conversation
        conversation = None
        
        if email_data.conversation_id:
            try:
                conversation = Conversation.objects.get(id=email_data.conversation_id)
            except Conversation.DoesNotExist:
                pass
        
        # If no conversation, try to find by lead and campaign
        if not conversation and email_data.lead_id and email_data.campaign_id:
            from models.lead import Lead
            from models.campaign import Campaign
            
            try:
                lead = Lead.objects.get(id=email_data.lead_id)
                campaign = Campaign.objects.get(id=email_data.campaign_id)
                
                conversation, created = Conversation.objects.get_or_create(
                    campaign=campaign,
                    lead=lead,
                    defaults={
                        'subject': email_data.subject,
                        'channel': 'Email'
                    }
                )
            except Exception as e:
                logger.error(f"Error finding conversation: {e}")
                return {
                    "status": "error",
                    "message": f"Could not find or create conversation: {str(e)}"
                }, 400
        
        if not conversation:
            return {
                "status": "error",
                "message": "Could not identify conversation"
            }, 400
        
        # Handle the response using ResponseHandlerAgent
        result = ResponseHandlerAgent.handle_response(
            conversation_id=conversation.id,
            customer_message=email_data.body
        )
        
        if result.get('success'):
            return {
                "status": "success",
                "message": "Response processed successfully",
                "data": {
                    "conversation_id": conversation.id,
                    "agent_response": result.get('agent_response'),
                    "goal_detected": result.get('goal_detected', False),
                    "goal_type": result.get('goal_type')
                }
            }
        else:
            return {
                "status": "error",
                "message": result.get('error', 'Failed to process response')
            }, 500
        
    except Exception as e:
        logger.error(f"Error in email webhook: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500

