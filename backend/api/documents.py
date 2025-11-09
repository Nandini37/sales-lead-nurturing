"""
Document Ingestion API endpoints
"""
from ninja import Router, File
from ninja.files import UploadedFile
from typing import Dict
from services.document_service import DocumentService
import logging

logger = logging.getLogger(__name__)

router = Router(tags=["documents"])


@router.post("/upload", response=Dict)
def upload_document(request, file: UploadedFile = File(...), project_name: str = None):
    """
    Upload and process a brochure document
    
    Pipeline:
    1. File Upload
    2. Chunking/Splitting
    3. Embedding
    4. Storage in ChromaDB
    """
    try:
        result = DocumentService.process_document(
            uploaded_file=file,
            project_name=project_name
        )
        
        if result.get('success'):
            return {
                "status": "success",
                "message": "Document processed successfully",
                "data": {
                    "document_id": result.get('document_id'),
                    "chunks_count": result.get('chunks_count'),
                    "file_name": result.get('file_name')
                }
            }
        else:
            return {
                "status": "error",
                "message": result.get('error', 'Unknown error'),
                "data": None
            }, 400
            
    except Exception as e:
        logger.error(f"Error in document upload: {e}")
        return {
            "status": "error",
            "message": str(e),
            "data": None
        }, 500


@router.delete("/{document_id}", response=Dict)
def delete_document(request, document_id: int):
    """Delete a document and its chunks"""
    try:
        result = DocumentService.delete_document(document_id)
        
        if result.get('success'):
            return {
                "status": "success",
                "message": "Document deleted successfully"
            }
        else:
            return {
                "status": "error",
                "message": result.get('error', 'Unknown error')
            }, 404
            
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        return {
            "status": "error",
            "message": str(e)
        }, 500

