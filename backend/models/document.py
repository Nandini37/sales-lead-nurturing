from django.db import models
import os


class Document(models.Model):
    """Brochure document metadata"""
    
    # File information
    file_name = models.CharField(max_length=255)
    original_file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_size = models.BigIntegerField()  # Size in bytes
    file_type = models.CharField(max_length=50)  # pdf, docx, etc.
    
    # Project association
    project_name = models.CharField(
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
    
    # Processing status
    processing_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    # Vector store information
    chunks_count = models.IntegerField(default=0)
    chroma_collection = models.CharField(max_length=100, default='brochure_documents')
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'documents'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project_name']),
            models.Index(fields=['processing_status']),
        ]
    
    def __str__(self):
        return f"{self.original_file_name} - {self.project_name or 'Unknown'}"
    
    @property
    def file_extension(self):
        return os.path.splitext(self.original_file_name)[1].lower()

