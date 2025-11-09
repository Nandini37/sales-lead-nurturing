from django.db import models
from django.core.validators import MinValueValidator


class Lead(models.Model):
    """CRM Lead model matching Excel structure"""
    
    # Basic Information
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Lead Details
    project_enquired = models.CharField(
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
        ],
        blank=True,
        null=True
    )
    
    budget = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        blank=True,
        null=True
    )
    
    unit_type = models.CharField(
        max_length=50,
        choices=[
            ('studio', 'Studio'),
            ('1 bed', '1 Bed'),
            ('2 bed', '2 Bed'),
            ('2 bed w study', '2 Bed w Study'),
            ('3 bed', '3 Bed'),
            ('4 bed', '4 Bed'),
            ('Duplex', 'Duplex'),
            ('Penthouse', 'Penthouse'),
        ],
        blank=True,
        null=True
    )
    
    lead_status = models.CharField(
        max_length=50,
        choices=[
            ('Not Connected', 'Not Connected'),
            ('Connected', 'Connected'),
            ('Visit scheduled', 'Visit scheduled'),
            ('Visit done not purchased', 'Visit done not purchased'),
            ('Purchased', 'Purchased'),
            ('Not interested', 'Not interested'),
        ],
        default='Not Connected'
    )
    
    # Conversation Data
    last_conversation_date = models.DateField(blank=True, null=True)
    last_conversation_summary = models.TextField(blank=True, null=True)
    
    # Additional CRM Fields
    family_size = models.IntegerField(blank=True, null=True)
    location_preference = models.CharField(max_length=255, blank=True, null=True)
    purchase_motive = models.TextField(blank=True, null=True)
    financing_options = models.TextField(blank=True, null=True)
    demographics = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'leads'
        ordering = ['-last_conversation_date', '-created_at']
        indexes = [
            models.Index(fields=['project_enquired']),
            models.Index(fields=['lead_status']),
            models.Index(fields=['last_conversation_date']),
            models.Index(fields=['unit_type']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.email}"

