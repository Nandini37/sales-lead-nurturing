"""
ChromaDB manager for managing two collections:
1. vanna_training - For Vanna T2SQL training data
2. brochure_documents - For brochure document vectors
"""
import chromadb
from chromadb.config import Settings
from django.conf import settings
import logging
from typing import List, Dict, Optional
from core.embeddings import EmbeddingService

logger = logging.getLogger(__name__)


class ChromaDBManager:
    """Manager for ChromaDB collections"""
    
    _client = None
    _vanna_collection = None
    _brochure_collection = None
    
    # Collection names
    VANNA_COLLECTION = "vanna_training"
    BROCHURE_COLLECTION = "brochure_documents"
    
    @classmethod
    def get_client(cls):
        """Get or initialize ChromaDB client (singleton pattern)"""
        if cls._client is None:
            chroma_path = getattr(settings, 'CHROMA_DB_PATH', './chroma_db')
            logger.info(f"Initializing ChromaDB client at: {chroma_path}")
            cls._client = chromadb.PersistentClient(
                path=chroma_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info("ChromaDB client initialized successfully")
        return cls._client
    
    @classmethod
    def get_vanna_collection(cls):
        """Get or create the Vanna training collection"""
        if cls._vanna_collection is None:
            client = cls.get_client()
            try:
                cls._vanna_collection = client.get_collection(
                    name=cls.VANNA_COLLECTION
                )
                logger.info(f"Retrieved existing collection: {cls.VANNA_COLLECTION}")
            except Exception:
                # Collection doesn't exist, create it
                cls._vanna_collection = client.create_collection(
                    name=cls.VANNA_COLLECTION,
                    metadata={"description": "Vanna T2SQL training data"}
                )
                logger.info(f"Created new collection: {cls.VANNA_COLLECTION}")
        return cls._vanna_collection
    
    @classmethod
    def get_brochure_collection(cls):
        """Get or create the brochure documents collection"""
        if cls._brochure_collection is None:
            client = cls.get_client()
            try:
                cls._brochure_collection = client.get_collection(
                    name=cls.BROCHURE_COLLECTION
                )
                logger.info(f"Retrieved existing collection: {cls.BROCHURE_COLLECTION}")
            except Exception:
                # Collection doesn't exist, create it
                cls._brochure_collection = client.create_collection(
                    name=cls.BROCHURE_COLLECTION,
                    metadata={"description": "Brochure document vectors"}
                )
                logger.info(f"Created new collection: {cls.BROCHURE_COLLECTION}")
        return cls._brochure_collection
    
    @classmethod
    def add_to_vanna_collection(
        cls,
        documents: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ):
        """
        Add documents to Vanna training collection
        
        Args:
            documents: List of document texts (DDL, SQL examples, documentation)
            metadatas: Optional list of metadata dicts
            ids: Optional list of document IDs
        """
        collection = cls.get_vanna_collection()
        
        # Generate embeddings
        embeddings = EmbeddingService.embed_texts(documents)
        
        # Prepare data
        if ids is None:
            ids = [f"vanna_{i}" for i in range(len(documents))]
        if metadatas is None:
            metadatas = [{}] * len(documents)
        
        # Add to collection
        collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Added {len(documents)} documents to {cls.VANNA_COLLECTION}")
    
    @classmethod
    def query_vanna_collection(
        cls,
        query_text: str,
        n_results: int = 5
    ) -> Dict:
        """
        Query Vanna training collection
        
        Args:
            query_text: Query text
            n_results: Number of results to return
            
        Returns:
            Dict with documents, metadatas, distances, and ids
        """
        collection = cls.get_vanna_collection()
        query_embedding = EmbeddingService.embed_text(query_text)
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
    
    @classmethod
    def add_to_brochure_collection(
        cls,
        documents: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """
        Add brochure document chunks to collection
        
        Args:
            documents: List of document chunk texts
            metadatas: List of metadata dicts (should include project_name, chunk_index, etc.)
            ids: List of unique document IDs
        """
        collection = cls.get_brochure_collection()
        
        # Generate embeddings
        embeddings = EmbeddingService.embed_texts(documents)
        
        # Add to collection
        collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        logger.info(f"Added {len(documents)} chunks to {cls.BROCHURE_COLLECTION}")
    
    @classmethod
    def query_brochure_collection(
        cls,
        query_text: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Query brochure documents collection
        
        Args:
            query_text: Query text
            n_results: Number of results to return
            filter_metadata: Optional metadata filter (e.g., {"project_name": "Altura"})
            
        Returns:
            Dict with documents, metadatas, distances, and ids
        """
        collection = cls.get_brochure_collection()
        query_embedding = EmbeddingService.embed_text(query_text)
        
        where = filter_metadata if filter_metadata else None
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where
        )
        return results
    
    @classmethod
    def delete_from_brochure_collection(cls, ids: List[str]):
        """Delete documents from brochure collection by IDs"""
        collection = cls.get_brochure_collection()
        collection.delete(ids=ids)
        logger.info(f"Deleted {len(ids)} documents from {cls.BROCHURE_COLLECTION}")
    
    @classmethod
    def reset_collection(cls, collection_name: str):
        """Reset a collection (delete all data)"""
        client = cls.get_client()
        try:
            client.delete_collection(name=collection_name)
            logger.info(f"Deleted collection: {collection_name}")
        except Exception as e:
            logger.warning(f"Collection {collection_name} may not exist: {e}")
        
        # Reset cached collection
        if collection_name == cls.VANNA_COLLECTION:
            cls._vanna_collection = None
        elif collection_name == cls.BROCHURE_COLLECTION:
            cls._brochure_collection = None

