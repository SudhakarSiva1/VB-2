"""
Groq AI Service using requests library
Fixed version that properly handles Groq API responses
"""

import os
import requests
import json
from typing import List, Dict, Any, Optional
from loguru import logger


class GroqService:
    """Groq AI service for chat completions"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
        self.base_url = "https://api.groq.com/openai/v1"
        
        if not self.api_key:
            logger.warning("GROQ_API_KEY not found in environment variables")
    
    async def generate_response(
        self, 
        query: str,
        context: Optional[List[str]] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7
    ) -> str:
        """Generate AI response with optional RAG context"""
        
        if not self.api_key:
            logger.error("Groq API key not configured")
            return "❌ Groq API key not configured. Please set GROQ_API_KEY in your .env file."
        
        try:
            # Build messages from query and context
            messages = []
            
            if context:
                context_text = "\n\n".join(context)
                system_message = f"You are a helpful AI assistant. Use the following context to answer the user's question. If the context doesn't contain relevant information, say so politely.\n\nContext:\n{context_text}"
                messages.append({"role": "system", "content": system_message})
            else:
                messages.append({"role": "system", "content": "You are a helpful AI assistant."})
            
            messages.append({"role": "user", "content": query})
            
            # Prepare request
            url = f"{self.base_url}/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens or 1000,
                "temperature": temperature,
                "top_p": 1.0,
                "stream": False
            }
            
            logger.info(f"Making Groq API request to model: {self.model}")
            
            # Make request using requests library (fixes the urllib encoding issue)
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    logger.info(f"✅ Groq response received: {len(content)} characters")
                    return content
                else:
                    logger.error("Unexpected response format from Groq")
                    return "❌ Unexpected response format from Groq API"
            
            elif response.status_code == 403:
                error_detail = response.text
                logger.error(f"Groq API access denied: {error_detail}")
                return f"❌ Groq API access denied. Please check your API key and account status.\nError: {error_detail}"
            
            elif response.status_code == 429:
                logger.error("Groq API rate limit exceeded")
                return "❌ Rate limit exceeded. Please try again in a moment."
            
            else:
                logger.error(f"Groq API error {response.status_code}: {response.text}")
                return f"❌ Groq API error {response.status_code}: {response.text}"
                
        except requests.exceptions.Timeout:
            logger.error("Groq API request timeout")
            return "❌ Request timeout. Please try again."
            
        except requests.exceptions.ConnectionError:
            logger.error("Failed to connect to Groq API")
            return "❌ Connection error. Please check your internet connection."
            
        except Exception as e:
            logger.error(f"Unexpected error calling Groq API: {str(e)}")
            return f"❌ Unexpected error: {str(e)}"

    async def generate_rag_response(self, query: str, context: str, **kwargs) -> str:
        """Generate RAG response with context"""
        
        rag_prompt = f"""You are a helpful AI assistant. Use the following context to answer the user's question. If the context doesn't contain relevant information, say so politely.

Context:
{context}

Question: {query}

Answer:"""

        messages = [
            {"role": "system", "content": "You are a helpful AI assistant that answers questions based on provided context."},
            {"role": "user", "content": rag_prompt}
        ]
        
        return await self.generate_response(messages, **kwargs)


class GroqVisionService:
    """Groq Vision Service (placeholder - Groq doesn't have vision models yet)"""
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        logger.info("GroqVisionService initialized (vision models not yet available)")
    
    async def analyze_image(self, image_data: bytes, query: str) -> str:
        """Analyze image with query (placeholder implementation)"""
        
        logger.warning("Groq vision models not yet available")
        
        return """🔍 **Image Analysis Result:**

⚠️ **Note**: Groq doesn't currently offer vision models like GPT-4 Vision. 

**What I can tell you:**
- Image received and processed successfully
- File size: {} bytes
- Query: "{}"

**Recommendations:**
1. For vision capabilities, consider using OpenAI GPT-4 Vision
2. Or switch to mock mode to test the UI functionality
3. Groq may add vision models in the future

**Current Groq Models Available:**
- llama3-8b-8192 (text only)
- llama3-70b-8192 (text only) 
- mixtral-8x7b-32768 (text only)
- gemma-7b-it (text only)

Would you like to switch to text-based AI assistance instead?""".format(
            len(image_data), query
        )
