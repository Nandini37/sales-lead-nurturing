"""
Embedding service using sentence-transformers
"""
from sentence_transformers import SentenceTransformer
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using sentence-transformers"""
    
    _model = None
    _model_name = "sentence-transformers/all-MiniLM-L6-v2"
    
    @classmethod
    def get_model(cls):
        """Get or initialize the embedding model (singleton pattern)"""
        if cls._model is None:
            logger.info(f"Loading embedding model: {cls._model_name}")
            cls._model = SentenceTransformer(cls._model_name)
            logger.info("Embedding model loaded successfully")
        return cls._model
    
    @classmethod
    def embed_text(cls, text: str) -> list:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        model = cls.get_model()
        embedding = model.encode(text, convert_to_numpy=True).tolist()
        return embedding
    
    @classmethod
    def embed_texts(cls, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple texts (batch processing)
        
        Args:
            texts: List of input texts to embed
            
        Returns:
            List of embedding vectors
        """
        model = cls.get_model()
        embeddings = model.encode(texts, convert_to_numpy=True).tolist()
        return embeddings
    
    @classmethod
    def get_embedding_dimension(cls) -> int:
        """Get the dimension of the embedding vectors"""
        model = cls.get_model()
        # all-MiniLM-L6-v2 produces 384-dimensional embeddings
        return model.get_sentence_embedding_dimension()

