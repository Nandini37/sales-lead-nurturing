from django.db import models


class Conversation(models.Model):
    """Conversation thread between AI agent and customer"""
    
    campaign = models.ForeignKey(
        'Campaign',
        on_delete=models.CASCADE,
        related_name='conversations'
    )
    lead = models.ForeignKey(
        'Lead',
        on_delete=models.CASCADE,
        related_name='conversations'
    )
    
    # Conversation metadata
    subject = models.CharField(max_length=255, blank=True, null=True)
    channel = models.CharField(
        max_length=20,
        choices=[
            ('Email', 'Email'),
            ('WhatsApp', 'WhatsApp'),
        ],
        default='Email'
    )
    
    # Goal tracking
    goal_achieved = models.BooleanField(default=False)
    goal_type = models.CharField(
        max_length=50,
        choices=[
            ('property_visit', 'Property Visit'),
            ('sales_call', 'Sales Call'),
            ('appointment', 'Appointment'),
        ],
        blank=True,
        null=True
    )
    goal_scheduled_at = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'conversations'
        ordering = ['-last_message_at']
        indexes = [
            models.Index(fields=['campaign', 'lead']),
            models.Index(fields=['goal_achieved']),
        ]
    
    def __str__(self):
        return f"{self.lead.name} - {self.campaign.name}"


class Message(models.Model):
    """Individual message in a conversation thread"""
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    
    # Message content
    content = models.TextField()
    
    # Sender type
    sender_type = models.CharField(
        max_length=20,
        choices=[
            ('customer', 'Customer'),
            ('agent', 'AI Agent'),
        ]
    )
    
    # Intent detection (for customer messages)
    detected_intent = models.CharField(max_length=100, blank=True, null=True)
    intent_confidence = models.FloatField(blank=True, null=True)
    
    # Metadata
    external_message_id = models.CharField(max_length=255, blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender_type']),
        ]
    
    def __str__(self):
        return f"{self.sender_type} - {self.created_at}"

