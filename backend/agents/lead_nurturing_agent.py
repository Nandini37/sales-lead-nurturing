"""
Lead Nurturing Workflow Agent using LangGraph
"""
from typing import TypedDict, Literal, List, Optional
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from django.conf import settings
from models.campaign import Campaign, CampaignLead
from models.lead import Lead
from services.message_service import MessageService
from agents.tools.t2sql_tool import T2SQLTool
import logging

logger = logging.getLogger(__name__)


class NurturingState(TypedDict):
    """State for lead nurturing workflow"""
    campaign_id: Optional[int]
    filter_criteria: dict
    leads: List[dict]
    campaign_project: str
    sales_offer: Optional[str]
    messages_generated: List[dict]
    status: Literal["filtering", "generating", "sending", "completed", "error"]
    error: Optional[str]


class LeadNurturingAgent:
    """LangGraph workflow for lead nurturing campaign"""
    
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
    def filter_leads(state: NurturingState) -> NurturingState:
        """Step 1: Filter leads based on criteria"""
        try:
            logger.info(f"Filtering leads with criteria: {state.get('filter_criteria')}")
            
            # Build query from filter criteria
            criteria = state.get('filter_criteria', {})
            query_parts = []
            
            if criteria.get('project_enquired'):
                query_parts.append(f"project_enquired = '{criteria['project_enquired']}'")
            
            if criteria.get('budget_min') or criteria.get('budget_max'):
                if criteria.get('budget_min') and criteria.get('budget_max'):
                    query_parts.append(
                        f"budget BETWEEN {criteria['budget_min']} AND {criteria['budget_max']}"
                    )
                elif criteria.get('budget_min'):
                    query_parts.append(f"budget >= {criteria['budget_min']}")
                elif criteria.get('budget_max'):
                    query_parts.append(f"budget <= {criteria['budget_max']}")
            
            if criteria.get('unit_type'):
                unit_types = criteria['unit_type']
                if isinstance(unit_types, list):
                    unit_types_str = "', '".join(unit_types)
                    query_parts.append(f"unit_type IN ('{unit_types_str}')")
                else:
                    query_parts.append(f"unit_type = '{unit_types}'")
            
            if criteria.get('lead_status'):
                query_parts.append(f"lead_status = '{criteria['lead_status']}'")
            
            if criteria.get('last_conversation_date_from') or criteria.get('last_conversation_date_to'):
                if criteria.get('last_conversation_date_from') and criteria.get('last_conversation_date_to'):
                    query_parts.append(
                        f"last_conversation_date BETWEEN '{criteria['last_conversation_date_from']}' "
                        f"AND '{criteria['last_conversation_date_to']}'"
                    )
                elif criteria.get('last_conversation_date_from'):
                    query_parts.append(f"last_conversation_date >= '{criteria['last_conversation_date_from']}'")
                elif criteria.get('last_conversation_date_to'):
                    query_parts.append(f"last_conversation_date <= '{criteria['last_conversation_date_to']}'")
            
            if query_parts:
                where_clause = " AND ".join(query_parts)
                query = f"SELECT * FROM leads WHERE {where_clause};"
            else:
                query = "SELECT * FROM leads LIMIT 100;"
            
            # Execute query
            result = T2SQLTool.execute_query(query, sql=query)
            
            if result.get('success'):
                leads = result.get('results', [])
                state['leads'] = leads
                state['status'] = 'generating'
                logger.info(f"Filtered {len(leads)} leads")
            else:
                state['status'] = 'error'
                state['error'] = result.get('error', 'Failed to filter leads')
            
        except Exception as e:
            logger.error(f"Error filtering leads: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @staticmethod
    def generate_messages(state: NurturingState) -> NurturingState:
        """Step 2: Generate personalized messages for each lead"""
        try:
            logger.info("Generating personalized messages")
            
            leads = state.get('leads', [])
            campaign_project = state.get('campaign_project', '')
            sales_offer = state.get('sales_offer')
            messages = []
            
            for lead_data in leads:
                try:
                    # Get Lead object
                    lead_id = lead_data.get('id')
                    if not lead_id:
                        continue
                    
                    lead = Lead.objects.get(id=lead_id)
                    
                    # Generate personalized message
                    message_text = MessageService.generate_personalized_message(
                        lead=lead,
                        campaign_project=campaign_project,
                        sales_offer=sales_offer
                    )
                    
                    messages.append({
                        'lead_id': lead_id,
                        'lead_name': lead.name,
                        'lead_email': lead.email,
                        'message': message_text
                    })
                    
                except Lead.DoesNotExist:
                    continue
                except Exception as e:
                    logger.error(f"Error generating message for lead {lead_data.get('id')}: {e}")
                    continue
            
            state['messages_generated'] = messages
            state['status'] = 'sending'
            logger.info(f"Generated {len(messages)} personalized messages")
            
        except Exception as e:
            logger.error(f"Error generating messages: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @staticmethod
    def send_messages(state: NurturingState) -> NurturingState:
        """Step 3: Send messages to leads"""
        try:
            logger.info("Sending messages to leads")
            
            campaign_id = state.get('campaign_id')
            messages = state.get('messages_generated', [])
            
            if not campaign_id:
                state['status'] = 'error'
                state['error'] = 'Campaign ID not provided'
                return state
            
            campaign = Campaign.objects.get(id=campaign_id)
            sent_count = 0
            
            for msg_data in messages:
                try:
                    lead_id = msg_data.get('lead_id')
                    lead = Lead.objects.get(id=lead_id)
                    
                    # Create or get CampaignLead
                    campaign_lead, created = CampaignLead.objects.get_or_create(
                        campaign=campaign,
                        lead=lead
                    )
                    
                    # TODO: Send actual email (mock for now)
                    # For now, just mark as sent
                    campaign_lead.message_sent = True
                    from django.utils import timezone
                    campaign_lead.message_sent_at = timezone.now()
                    campaign_lead.save()
                    
                    sent_count += 1
                    
                except Exception as e:
                    logger.error(f"Error sending message to lead {msg_data.get('lead_id')}: {e}")
                    continue
            
            # Update campaign metrics
            campaign.messages_sent_count = sent_count
            campaign.leads_shortlisted_count = len(messages)
            campaign.save()
            
            state['status'] = 'completed'
            logger.info(f"Sent {sent_count} messages")
            
        except Campaign.DoesNotExist:
            state['status'] = 'error'
            state['error'] = 'Campaign not found'
        except Exception as e:
            logger.error(f"Error sending messages: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @classmethod
    def create_workflow(cls) -> StateGraph:
        """Create the lead nurturing workflow graph"""
        workflow = StateGraph(NurturingState)
        
        # Add nodes
        workflow.add_node("filter_leads", cls.filter_leads)
        workflow.add_node("generate_messages", cls.generate_messages)
        workflow.add_node("send_messages", cls.send_messages)
        
        # Set entry point
        workflow.set_entry_point("filter_leads")
        
        # Add edges
        workflow.add_edge("filter_leads", "generate_messages")
        workflow.add_edge("generate_messages", "send_messages")
        workflow.add_edge("send_messages", END)
        
        return workflow.compile()
    
    @classmethod
    def execute_campaign(cls, campaign_id: int) -> dict:
        """
        Execute a complete lead nurturing campaign
        
        Args:
            campaign_id: ID of the campaign to execute
            
        Returns:
            Dict with execution results
        """
        try:
            campaign = Campaign.objects.get(id=campaign_id)
            
            initial_state = NurturingState(
                campaign_id=campaign_id,
                filter_criteria=campaign.filter_criteria,
                leads=[],
                campaign_project=campaign.campaign_project,
                sales_offer=campaign.sales_offer_details,
                messages_generated=[],
                status="filtering",
                error=None
            )
            
            workflow = cls.create_workflow()
            result = workflow.invoke(initial_state)
            
            return {
                'success': result.get('status') == 'completed',
                'status': result.get('status'),
                'leads_count': len(result.get('leads', [])),
                'messages_count': len(result.get('messages_generated', [])),
                'error': result.get('error')
            }
            
        except Campaign.DoesNotExist:
            return {
                'success': False,
                'error': 'Campaign not found'
            }
        except Exception as e:
            logger.error(f"Error executing campaign: {e}")
            return {
                'success': False,
                'error': str(e)
            }

