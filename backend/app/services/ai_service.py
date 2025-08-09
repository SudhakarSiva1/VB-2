import os
import openai
from typing import List, Optional
from loguru import logger

class AIService:
    """Service for AI chat completions and text generation"""
    
    def __init__(self):
        """Initialize the AI service with OpenAI client"""
        self.client = openai.AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.chat_model = os.getenv("CHAT_MODEL", "gpt-4")
        self.max_tokens = int(os.getenv("MAX_TOKENS", 2048))
        
    async def generate_response(
        self, 
        query: str, 
        context: Optional[List[str]] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Generate AI response with optional RAG context
        
        Args:
            query: User's question
            context: Retrieved document chunks for context
            max_tokens: Maximum tokens for response
            temperature: Response creativity level
            
        Returns:
            AI-generated response string
        """
        try:
            # Build system prompt
            system_prompt = self._build_system_prompt(context)
            
            # Prepare messages
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ]
            
            # Generate response
            response = await self.client.chat.completions.create(
                model=self.chat_model,
                messages=messages,
                max_tokens=max_tokens or self.max_tokens,
                temperature=temperature,
                stream=False
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            raise Exception(f"AI service error: {str(e)}")
    
    def _build_system_prompt(self, context: Optional[List[str]] = None) -> str:
        """Build system prompt with optional context"""
        base_prompt = """You are a helpful AI assistant that provides accurate and informative responses. 
        You are knowledgeable, professional, and always aim to be helpful."""
        
        if context and len(context) > 0:
            context_text = "\n\n".join(context)
            rag_prompt = f"""
            
IMPORTANT: Use the following context from uploaded documents to answer the user's question. 
If the context is relevant, base your answer primarily on this information. 
If the context doesn't contain relevant information, clearly state that and provide a general answer.

CONTEXT:
{context_text}

Instructions:
1. Always prioritize information from the provided context when relevant
2. If using context, cite which parts of the documents you're referencing
3. If context is not relevant to the question, clearly state this
4. Provide accurate, helpful responses based on the available information
"""
            return base_prompt + rag_prompt
        
        return base_prompt
    
    async def check_connection(self) -> bool:
        """Check if AI service is properly connected"""
        try:
            response = await self.client.chat.completions.create(
                model=self.chat_model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            return True
        except Exception as e:
            logger.error(f"AI service connection check failed: {str(e)}")
            return False
