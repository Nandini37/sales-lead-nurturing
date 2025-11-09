from django.db import models
from django.contrib.auth.models import User


class Campaign(models.Model):
    """Lead Nurturing Campaign model"""
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    
    # Campaign Project (target project being marketed)
    campaign_project = models.CharField(
        max_length=255,
        choices=[
            ('Altura', 'Altura'),
            ('Beachgate by Address', 'Beachgate by Address'),
            ('Damac Bay by Cavalli', 'Damac Bay by Cavalli'),
            ('DLF West Park', 'DLF West Park'),
            ('Godrej Vistas', 'Godrej Vistas'),
            ('Lumina Grand', 'Lumina Grand'),
            ('Sobha Crest', 'Sobha Crest'),
            ('Sobha Waves', 'Sobha Waves'),
        ]
    )
    
    # Message Channel
    message_channel = models.CharField(
        max_length=20,
        choices=[
            ('Email', 'Email'),
            ('WhatsApp', 'WhatsApp'),
        ],
        default='Email'
    )
    
    # Sales Offer
    sales_offer_details = models.TextField(blank=True, null=True)
    
    # Filter Criteria (stored as JSON for flexibility)
    filter_criteria = models.JSONField(default=dict)
    
    # Campaign Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('completed', 'Completed'),
            ('paused', 'Paused'),
        ],
        default='draft'
    )
    
    # Metrics
    leads_shortlisted_count = models.IntegerField(default=0)
    messages_sent_count = models.IntegerField(default=0)
    responses_received_count = models.IntegerField(default=0)
    goals_achieved_count = models.IntegerField(default=0)
    
    # Created by
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='campaigns'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.campaign_project}"


class CampaignLead(models.Model):
    """Many-to-many relationship between Campaign and Lead"""
    
    campaign = models.ForeignKey(
        Campaign,
        on_delete=models.CASCADE,
        related_name='campaign_leads'
    )
    lead = models.ForeignKey(
        'Lead',
        on_delete=models.CASCADE,
        related_name='campaign_participations'
    )
    
    # Status tracking
    message_sent = models.BooleanField(default=False)
    message_sent_at = models.DateTimeField(blank=True, null=True)
    responded = models.BooleanField(default=False)
    goal_achieved = models.BooleanField(default=False)
    goal_achieved_at = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'campaign_leads'
        unique_together = ['campaign', 'lead']
        indexes = [
            models.Index(fields=['campaign', 'responded']),
            models.Index(fields=['campaign', 'goal_achieved']),
        ]
    
    def __str__(self):
        return f"{self.campaign.name} - {self.lead.name}"

