"""
Message personalization service for hyper-personalized lead nurturing messages
"""
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from django.conf import settings
from agents.tools.rag_tool import DocumentRAGTool
from models.lead import Lead
import logging

logger = logging.getLogger(__name__)


class MessageService:
    """Service for generating hyper-personalized messages"""
    
    _llm = None
    
    @classmethod
    def get_llm(cls):
        """Get or initialize LLM"""
        if cls._llm is None:
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', '')
            cls._llm = ChatAnthropic(
                model="claude-3-sonnet-20240229",
                temperature=0.7,
                api_key=api_key
            )
        return cls._llm
    
    @staticmethod
    def generate_personalized_message(
        lead: Lead,
        campaign_project: str,
        sales_offer: str = None
    ) -> str:
        """
        Generate hyper-personalized message for a lead
        
        Args:
            lead: Lead object with CRM data
            campaign_project: Target project being marketed
            sales_offer: Optional sales offer details
            
        Returns:
            Personalized message text
        """
        try:
            # Get project features from RAG
            project_features = DocumentRAGTool.get_project_features(campaign_project)
            
            # Build lead context
            lead_context = MessageService._build_lead_context(lead)
            
            # Build prompt
            prompt_template = ChatPromptTemplate.from_messages([
                ("system", """You are an expert real estate sales assistant. Your task is to write 
                hyper-personalized email messages to revive past customer leads and convert them 
                into property visits. The message should be:
                - Personalized based on the lead's past preferences and conversation history
                - Highlight relevant project features that match their preferences
                - Build urgency and create interest
                - Include a clear call-to-action for scheduling a property visit
                - Professional yet warm and engaging
                - Not too long (2-3 paragraphs maximum)"""),
                ("human", """Generate a personalized email message for this lead:

LEAD INFORMATION:
{lead_context}

TARGET PROJECT: {campaign_project}

PROJECT FEATURES:
{project_features}

SALES OFFER (if any):
{sales_offer}

Generate a compelling, personalized message that will encourage this lead to schedule a property visit.""")
            ])
            
            llm = MessageService.get_llm()
            chain = prompt_template | llm
            
            response = chain.invoke({
                "lead_context": lead_context,
                "campaign_project": campaign_project,
                "project_features": project_features,
                "sales_offer": sales_offer or "No special offer at this time."
            })
            
            message = response.content if hasattr(response, 'content') else str(response)
            
            # Add offer before CTA if provided
            if sales_offer:
                # Insert offer before the final call-to-action
                if "schedule" in message.lower() or "visit" in message.lower():
                    parts = message.rsplit(".", 1)
                    if len(parts) == 2:
                        message = f"{parts[0]}. {sales_offer} {parts[1]}"
            
            return message.strip()
            
        except Exception as e:
            logger.error(f"Error generating personalized message: {e}")
            # Fallback message
            return MessageService._generate_fallback_message(lead, campaign_project, sales_offer)
    
    @staticmethod
    def _build_lead_context(lead: Lead) -> str:
        """Build context string from lead data"""
        context_parts = []
        
        context_parts.append(f"Name: {lead.name}")
        context_parts.append(f"Email: {lead.email}")
        
        if lead.project_enquired:
            context_parts.append(f"Previously enquired about: {lead.project_enquired}")
        
        if lead.budget:
            context_parts.append(f"Budget: {lead.budget:,.0f}")
        
        if lead.unit_type:
            context_parts.append(f"Unit type preference: {lead.unit_type}")
        
        if lead.family_size:
            context_parts.append(f"Family size: {lead.family_size}")
        
        if lead.location_preference:
            context_parts.append(f"Location preference: {lead.location_preference}")
        
        if lead.purchase_motive:
            context_parts.append(f"Purchase motive: {lead.purchase_motive}")
        
        if lead.financing_options:
            context_parts.append(f"Financing interest: {lead.financing_options}")
        
        if lead.last_conversation_summary:
            context_parts.append(f"Last conversation summary: {lead.last_conversation_summary}")
        
        if lead.last_conversation_date:
            context_parts.append(f"Last contact date: {lead.last_conversation_date}")
        
        context_parts.append(f"Current lead status: {lead.lead_status}")
        
        return "\n".join(context_parts)
    
    @staticmethod
    def _generate_fallback_message(lead: Lead, campaign_project: str, sales_offer: str = None) -> str:
        """Generate a simple fallback message if LLM fails"""
        message = f"Dear {lead.name},\n\n"
        message += f"We hope this message finds you well. We wanted to reach out about {campaign_project}, "
        message += "a project that we believe might be of interest to you."
        
        if lead.unit_type:
            message += f" We noticed you were interested in {lead.unit_type} units, "
            message += f"and {campaign_project} offers excellent options in this category."
        
        if sales_offer:
            message += f"\n\n{sales_offer}"
        
        message += "\n\nWe would love to schedule a property visit at your convenience. "
        message += "Please let us know when would be a good time for you.\n\n"
        message += "Best regards,\nThe Sales Team"
        
        return message

