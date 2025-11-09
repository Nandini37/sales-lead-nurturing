"""
Document processing service for brochure ingestion
"""
import os
from pathlib import Path
from typing import List, Dict
import logging
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
import PyPDF2
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from core.chromadb_manager import ChromaDBManager
from models.document import Document

logger = logging.getLogger(__name__)


class DocumentService:
    """Service for processing and ingesting brochure documents"""
    
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        text = ""
        
        # Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed, trying PyPDF2: {e}")
            # Fallback to PyPDF2
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e2:
                logger.error(f"Both PDF extraction methods failed: {e2}")
                raise
        
        return text.strip()
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = None, chunk_overlap: int = None) -> List[str]:
        """
        Split text into chunks using recursive character splitting
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (default: CHUNK_SIZE)
            chunk_overlap: Overlap between chunks (default: CHUNK_OVERLAP)
            
        Returns:
            List of text chunks
        """
        chunk_size = chunk_size or DocumentService.CHUNK_SIZE
        chunk_overlap = chunk_overlap or DocumentService.CHUNK_OVERLAP
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        chunks = text_splitter.split_text(text)
        return chunks
    
    @staticmethod
    def process_document(
        uploaded_file: UploadedFile,
        project_name: str = None
    ) -> Dict:
        """
        Process uploaded document: extract, chunk, embed, and store
        
        Args:
            uploaded_file: Django uploaded file
            project_name: Optional project name
            
        Returns:
            Dict with processing results
        """
        # Save uploaded file temporarily
        media_root = Path(settings.MEDIA_ROOT)
        media_root.mkdir(parents=True, exist_ok=True)
        
        file_name = uploaded_file.name
        file_path = media_root / file_name
        
        try:
            # Save file
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            
            file_size = os.path.getsize(file_path)
            
            # Create Document record
            doc = Document.objects.create(
                file_name=file_name,
                original_file_name=uploaded_file.name,
                file_path=str(file_path),
                file_size=file_size,
                file_type=Path(file_name).suffix.lower(),
                project_name=project_name,
                processing_status='processing'
            )
            
            # Extract text
            logger.info(f"Extracting text from {file_name}")
            text = DocumentService.extract_text_from_pdf(str(file_path))
            
            if not text:
                doc.processing_status = 'failed'
                doc.error_message = "No text extracted from PDF"
                doc.save()
                return {
                    'success': False,
                    'error': 'No text extracted from PDF',
                    'document_id': doc.id
                }
            
            # Chunk text
            logger.info(f"Chunking text from {file_name}")
            chunks = DocumentService.chunk_text(text)
            
            if not chunks:
                doc.processing_status = 'failed'
                doc.error_message = "No chunks created from text"
                doc.save()
                return {
                    'success': False,
                    'error': 'No chunks created',
                    'document_id': doc.id
                }
            
            # Prepare metadata and IDs for ChromaDB
            metadatas = []
            ids = []
            
            for i, chunk in enumerate(chunks):
                metadata = {
                    'document_id': str(doc.id),
                    'file_name': file_name,
                    'project_name': project_name or 'Unknown',
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
                metadatas.append(metadata)
                ids.append(f"doc_{doc.id}_chunk_{i}")
            
            # Store in ChromaDB
            logger.info(f"Storing {len(chunks)} chunks in ChromaDB")
            ChromaDBManager.add_to_brochure_collection(
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            # Update document record
            doc.chunks_count = len(chunks)
            doc.processing_status = 'completed'
            doc.processed_at = doc.updated_at
            doc.save()
            
            logger.info(f"Successfully processed document {doc.id}: {len(chunks)} chunks")
            
            return {
                'success': True,
                'document_id': doc.id,
                'chunks_count': len(chunks),
                'file_name': file_name
            }
            
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            if 'doc' in locals():
                doc.processing_status = 'failed'
                doc.error_message = str(e)
                doc.save()
            
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def delete_document(document_id: int):
        """Delete document and its chunks from ChromaDB"""
        try:
            doc = Document.objects.get(id=document_id)
            
            # Delete chunks from ChromaDB
            chunk_ids = [f"doc_{document_id}_chunk_{i}" for i in range(doc.chunks_count)]
            ChromaDBManager.delete_from_brochure_collection(chunk_ids)
            
            # Delete file
            if os.path.exists(doc.file_path):
                os.remove(doc.file_path)
            
            # Delete document record
            doc.delete()
            
            return {'success': True}
            
        except Document.DoesNotExist:
            return {'success': False, 'error': 'Document not found'}
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return {'success': False, 'error': str(e)}

