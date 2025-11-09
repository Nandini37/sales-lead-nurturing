"""
Customer Response Handler Agent with intent detection and goal tracking
"""
from typing import TypedDict, Literal, Optional
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from django.conf import settings
from models.conversation import Conversation, Message
from models.campaign import Campaign, CampaignLead
from agents.tools.rag_tool import DocumentRAGTool
from django.utils import timezone
import logging
import re

logger = logging.getLogger(__name__)


class ResponseState(TypedDict):
    """State for customer response handling"""
    conversation_id: Optional[int]
    customer_message: str
    detected_intent: Optional[str]
    intent_confidence: Optional[float]
    goal_detected: bool
    goal_type: Optional[Literal["property_visit", "sales_call", "appointment"]]
    agent_response: Optional[str]
    status: Literal["analyzing", "responding", "goal_achieved", "completed", "error"]
    error: Optional[str]


class ResponseHandlerAgent:
    """Agent for handling customer responses with intent detection"""
    
    _llm = None
    
    @classmethod
    def get_llm(cls):
        """Get or initialize LLM"""
        if cls._llm is None:
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', '')
            cls._llm = ChatAnthropic(
                model="claude-3-sonnet-20240229",
                temperature=0.3,
                api_key=api_key
            )
        return cls._llm
    
    @staticmethod
    def detect_intent(state: ResponseState) -> ResponseState:
        """Step 1: Detect intent from customer message"""
        try:
            customer_message = state.get('customer_message', '').lower()
            
            # Keywords for goal detection
            visit_keywords = ['visit', 'viewing', 'tour', 'see the property', 'schedule a visit', 'book a visit']
            call_keywords = ['call', 'phone', 'speak', 'talk', 'discuss', 'consultation']
            appointment_keywords = ['appointment', 'meeting', 'schedule', 'book', 'arrange']
            
            # Check for goal keywords
            goal_detected = False
            goal_type = None
            
            if any(keyword in customer_message for keyword in visit_keywords):
                goal_detected = True
                goal_type = "property_visit"
            elif any(keyword in customer_message for keyword in call_keywords):
                goal_detected = True
                goal_type = "sales_call"
            elif any(keyword in customer_message for keyword in appointment_keywords):
                goal_detected = True
                goal_type = "appointment"
            
            # Use LLM for more sophisticated intent detection
            try:
                prompt = ChatPromptTemplate.from_messages([
                    ("system", """You are an intent detection system. Analyze customer messages and determine:
1. Intent category: question, interest, objection, goal (visit/call/appointment), or other
2. Confidence level (0.0 to 1.0)
3. Whether a goal is achieved (property visit, sales call, or appointment)

Respond in format: INTENT|CONFIDENCE|GOAL_TYPE
Example: interest|0.85|property_visit"""),
                    ("human", "Customer message: {message}\n\nAnalysis:")
                ])
                
                llm = ResponseHandlerAgent.get_llm()
                chain = prompt | llm
                response = chain.invoke({"message": state.get('customer_message', '')})
                
                analysis = response.content if hasattr(response, 'content') else str(response)
                parts = analysis.strip().split('|')
                
                if len(parts) >= 2:
                    detected_intent = parts[0].strip()
                    try:
                        confidence = float(parts[1].strip())
                    except:
                        confidence = 0.7
                    
                    if len(parts) >= 3 and parts[2].strip() and parts[2].strip() != 'none':
                        goal_detected = True
                        goal_type = parts[2].strip()
                else:
                    detected_intent = "question"
                    confidence = 0.5
                    
            except Exception as e:
                logger.warning(f"LLM intent detection failed, using keyword matching: {e}")
                detected_intent = "question"
                confidence = 0.6
            
            state['detected_intent'] = detected_intent
            state['intent_confidence'] = confidence
            state['goal_detected'] = goal_detected
            state['goal_type'] = goal_type
            state['status'] = 'responding'
            
            logger.info(f"Detected intent: {detected_intent}, Goal: {goal_detected}, Type: {goal_type}")
            
        except Exception as e:
            logger.error(f"Error detecting intent: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @staticmethod
    def generate_response(state: ResponseState) -> ResponseState:
        """Step 2: Generate appropriate agent response"""
        try:
            customer_message = state.get('customer_message', '')
            detected_intent = state.get('detected_intent', 'question')
            goal_detected = state.get('goal_detected', False)
            goal_type = state.get('goal_type')
            
            # If goal is detected, create confirmation response
            if goal_detected and goal_type:
                if goal_type == "property_visit":
                    response = """Thank you for your interest! I'd be happy to schedule a property visit for you. 
                    Our sales team will contact you shortly to confirm the date and time. 
                    We look forward to showing you the property!"""
                elif goal_type == "sales_call":
                    response = """Thank you for your interest! I'll have one of our sales advisors call you 
                    to discuss your requirements and answer any questions. 
                    We'll contact you within 24 hours."""
                else:
                    response = """Thank you! I'll arrange an appointment for you. 
                    Our team will contact you to confirm the details."""
                
                state['agent_response'] = response
                state['status'] = 'goal_achieved'
                return state
            
            # For questions, use RAG to get project information
            try:
                # Extract project name from conversation if available
                conversation_id = state.get('conversation_id')
                project_name = None
                
                if conversation_id:
                    try:
                        conversation = Conversation.objects.get(id=conversation_id)
                        if conversation.campaign:
                            project_name = conversation.campaign.campaign_project
                    except:
                        pass
                
                # Query RAG for project information
                rag_result = DocumentRAGTool.query_and_answer(
                    query=customer_message,
                    project_name=project_name,
                    n_results=3
                )
                
                if rag_result.get('success'):
                    base_response = rag_result.get('answer', '')
                else:
                    base_response = "I'd be happy to help you with information about our properties."
                
                # Add urgency and CTA
                response = f"""{base_response}

I'd love to schedule a property visit so you can see everything in person. 
Would you like to book a viewing? We can arrange it at your convenience."""
                
            except Exception as e:
                logger.error(f"Error generating RAG response: {e}")
                response = """Thank you for your message! I'd be happy to help you with more information 
                about our properties. Would you like to schedule a property visit or speak with our sales team?"""
            
            state['agent_response'] = response
            state['status'] = 'completed'
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @staticmethod
    def update_conversation(state: ResponseState) -> ResponseState:
        """Step 3: Update conversation and track goals"""
        try:
            conversation_id = state.get('conversation_id')
            
            if not conversation_id:
                return state
            
            conversation = Conversation.objects.get(id=conversation_id)
            
            # Save customer message
            Message.objects.create(
                conversation=conversation,
                content=state.get('customer_message', ''),
                sender_type='customer',
                detected_intent=state.get('detected_intent'),
                intent_confidence=state.get('intent_confidence')
            )
            
            # Save agent response
            Message.objects.create(
                conversation=conversation,
                content=state.get('agent_response', ''),
                sender_type='agent'
            )
            
            # Update goal if detected
            if state.get('goal_detected'):
                conversation.goal_achieved = True
                conversation.goal_type = state.get('goal_type')
                # Set scheduled date (mock - would be set by sales team)
                conversation.goal_scheduled_at = timezone.now() + timezone.timedelta(days=2)
                conversation.save()
                
                # Update campaign metrics
                if conversation.campaign:
                    campaign_lead = CampaignLead.objects.filter(
                        campaign=conversation.campaign,
                        lead=conversation.lead
                    ).first()
                    
                    if campaign_lead:
                        campaign_lead.goal_achieved = True
                        campaign_lead.goal_achieved_at = timezone.now()
                        campaign_lead.responded = True
                        campaign_lead.save()
                    
                    # Update campaign
                    campaign = conversation.campaign
                    campaign.goals_achieved_count = CampaignLead.objects.filter(
                        campaign=campaign,
                        goal_achieved=True
                    ).count()
                    campaign.responses_received_count = CampaignLead.objects.filter(
                        campaign=campaign,
                        responded=True
                    ).count()
                    campaign.save()
                
                # Notify sales team (mock - would send email)
                logger.info(f"Goal achieved for conversation {conversation_id}: {state.get('goal_type')}")
            
            state['status'] = 'completed'
            
        except Conversation.DoesNotExist:
            state['status'] = 'error'
            state['error'] = 'Conversation not found'
        except Exception as e:
            logger.error(f"Error updating conversation: {e}")
            state['status'] = 'error'
            state['error'] = str(e)
        
        return state
    
    @classmethod
    def create_workflow(cls) -> StateGraph:
        """Create the response handler workflow graph"""
        workflow = StateGraph(ResponseState)
        
        # Add nodes
        workflow.add_node("detect_intent", cls.detect_intent)
        workflow.add_node("generate_response", cls.generate_response)
        workflow.add_node("update_conversation", cls.update_conversation)
        
        # Set entry point
        workflow.set_entry_point("detect_intent")
        
        # Add edges
        workflow.add_edge("detect_intent", "generate_response")
        workflow.add_edge("generate_response", "update_conversation")
        workflow.add_edge("update_conversation", END)
        
        return workflow.compile()
    
    @classmethod
    def handle_response(cls, conversation_id: int, customer_message: str) -> dict:
        """
        Handle a customer response
        
        Args:
            conversation_id: ID of the conversation
            customer_message: Customer's message text
            
        Returns:
            Dict with handling results
        """
        try:
            initial_state = ResponseState(
                conversation_id=conversation_id,
                customer_message=customer_message,
                detected_intent=None,
                intent_confidence=None,
                goal_detected=False,
                goal_type=None,
                agent_response=None,
                status="analyzing",
                error=None
            )
            
            workflow = cls.create_workflow()
            result = workflow.invoke(initial_state)
            
            return {
                'success': result.get('status') in ['completed', 'goal_achieved'],
                'status': result.get('status'),
                'agent_response': result.get('agent_response'),
                'goal_detected': result.get('goal_detected', False),
                'goal_type': result.get('goal_type'),
                'error': result.get('error')
            }
            
        except Exception as e:
            logger.error(f"Error handling response: {e}")
            return {
                'success': False,
                'error': str(e)
            }

