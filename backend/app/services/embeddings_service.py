import os
import numpy as np
import faiss
import pickle
import openai
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
import hashlib
import json

class EmbeddingsService:
    """Service for generating and managing embeddings with FAISS vector database"""
    
    def __init__(self):
        """Initialize embeddings service with OpenAI and FAISS"""
        self.client = openai.AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.embeddings_model = os.getenv("EMBEDDINGS_MODEL", "text-embedding-ada-002")
        self.vector_db_type = os.getenv("VECTOR_DB_TYPE", "faiss")
        
        # FAISS configuration
        self.dimension = 1536  # OpenAI embedding dimension
        self.index = None
        self.documents = []  # Store document metadata
        self.embeddings_cache = {}
        
        # Storage paths
        self.storage_dir = "data/embeddings"
        self.index_path = f"{self.storage_dir}/faiss_index.bin"
        self.metadata_path = f"{self.storage_dir}/metadata.pkl"
        self.cache_path = f"{self.storage_dir}/cache.json"
        
        # Create storage directory
        os.makedirs(self.storage_dir, exist_ok=True)
    
    async def initialize(self):
        """Initialize the vector database and load existing data"""
        try:
            # Create or load FAISS index
            if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
                logger.info("Loading existing FAISS index and metadata...")
                self.index = faiss.read_index(self.index_path)
                
                with open(self.metadata_path, 'rb') as f:
                    self.documents = pickle.load(f)
                
                # Load cache if exists
                if os.path.exists(self.cache_path):
                    with open(self.cache_path, 'r') as f:
                        self.embeddings_cache = json.load(f)
                        
                logger.info(f"Loaded {len(self.documents)} documents from storage")
            else:
                logger.info("Creating new FAISS index...")
                self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for similarity
                self.documents = []
                
            logger.info("Embeddings service initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing embeddings service: {str(e)}")
            raise Exception(f"Embeddings initialization failed: {str(e)}")
    
    async def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts"""
        try:
            # Check cache first
            cached_embeddings = []
            uncached_texts = []
            uncached_indices = []
            
            for i, text in enumerate(texts):
                text_hash = hashlib.md5(text.encode()).hexdigest()
                if text_hash in self.embeddings_cache:
                    cached_embeddings.append((i, self.embeddings_cache[text_hash]))
                else:
                    uncached_texts.append(text)
                    uncached_indices.append(i)
            
            # Generate embeddings for uncached texts
            all_embeddings = [None] * len(texts)
            
            # Fill cached embeddings
            for idx, embedding in cached_embeddings:
                all_embeddings[idx] = embedding
            
            # Generate new embeddings if needed
            if uncached_texts:
                response = await self.client.embeddings.create(
                    model=self.embeddings_model,
                    input=uncached_texts
                )
                
                # Cache new embeddings
                for i, (text_idx, text) in enumerate(zip(uncached_indices, uncached_texts)):
                    embedding = response.data[i].embedding
                    all_embeddings[text_idx] = embedding
                    
                    # Cache the embedding
                    text_hash = hashlib.md5(text.encode()).hexdigest()
                    self.embeddings_cache[text_hash] = embedding
                
                # Save cache periodically
                await self._save_cache()
            
            return np.array(all_embeddings, dtype=np.float32)
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise Exception(f"Embeddings generation failed: {str(e)}")
    
    async def add_documents(self, chunks: List[str], source: str):
        """Add document chunks to the vector database"""
        try:
            logger.info(f"Adding {len(chunks)} chunks from {source}")
            
            # Generate embeddings for chunks
            embeddings = await self.generate_embeddings(chunks)
            
            # Normalize embeddings for cosine similarity
            embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
            
            # Add to FAISS index
            self.index.add(embeddings)
            
            # Store metadata
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    "content": chunk,
                    "source": source,
                    "chunk_id": f"{source}_{len(self.documents) + i}",
                    "index": len(self.documents) + i
                }
                self.documents.append(doc_metadata)
            
            # Save to disk
            await self._save_index()
            
            logger.info(f"Successfully added {len(chunks)} chunks to vector database")
            
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise Exception(f"Document addition failed: {str(e)}")
    
    async def search_similar(self, query: str, k: int = 5) -> List[str]:
        """Search for similar documents"""
        try:
            if self.index.ntotal == 0:
                logger.warning("No documents in vector database")
                return []
            
            # Generate query embedding
            query_embedding = await self.generate_embeddings([query])
            query_embedding = query_embedding / np.linalg.norm(query_embedding)
            
            # Search FAISS index
            scores, indices = self.index.search(query_embedding, min(k, self.index.ntotal))
            
            # Return relevant documents
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.documents) and score > 0.1:  # Similarity threshold
                    doc = self.documents[idx]
                    results.append(f"Source: {doc['source']}\nContent: {doc['content']}")
            
            logger.info(f"Found {len(results)} similar documents for query")
            return results
            
        except Exception as e:
            logger.error(f"Error searching similar documents: {str(e)}")
            return []
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get vector database statistics"""
        return {
            "total_documents": len(self.documents),
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "cache_size": len(self.embeddings_cache),
            "storage_type": self.vector_db_type
        }
    
    async def _save_index(self):
        """Save FAISS index and metadata to disk"""
        try:
            faiss.write_index(self.index, self.index_path)
            
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.documents, f)
                
            logger.info("FAISS index and metadata saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving index: {str(e)}")
    
    async def _save_cache(self):
        """Save embeddings cache to disk"""
        try:
            with open(self.cache_path, 'w') as f:
                json.dump(self.embeddings_cache, f)
        except Exception as e:
            logger.warning(f"Error saving cache: {str(e)}")
    
    async def clear_database(self):
        """Clear all documents from the vector database"""
        try:
            self.index = faiss.IndexFlatIP(self.dimension)
            self.documents = []
            self.embeddings_cache = {}
            
            # Remove files
            for path in [self.index_path, self.metadata_path, self.cache_path]:
                if os.path.exists(path):
                    os.remove(path)
                    
            logger.info("Vector database cleared successfully")
            
        except Exception as e:
            logger.error(f"Error clearing database: {str(e)}")
            raise Exception(f"Database clear failed: {str(e)}")
