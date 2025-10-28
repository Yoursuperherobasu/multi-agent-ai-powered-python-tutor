"""
LLM service for interacting with Google Gemini Flash API.
Provides high-level interface for lesson generation, code evaluation, and Q&A.
"""

import google.generativeai as genai
from typing import Optional, Dict, Any, List
import json

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.google_api_key)


class LLMService:
    """Service for interacting with Google Gemini Flash LLM."""
    
    def __init__(
        self,
        model_name: str = None,
        temperature: float = None,
        max_tokens: int = None,
        top_p: float = None
    ):
        """
        Initialize LLM service.
        
        Args:
            model_name: Gemini model name (default from settings)
            temperature: Sampling temperature (default from settings)
            max_tokens: Maximum output tokens (default from settings)
            top_p: Top-p sampling parameter (default from settings)
        """
        # Use provided values or fall back to settings from .env
        self.model_name = model_name or settings.llm_model
        self.temperature = temperature or settings.llm_temperature
        self.max_tokens = max_tokens or settings.llm_max_tokens
        self.top_p = top_p or settings.llm_top_p
        
        # Initialize generation config
        self.generation_config = genai.types.GenerationConfig(
            temperature=self.temperature,
            max_output_tokens=self.max_tokens,
            top_p=self.top_p
        )
        
        # Initialize safety settings
        self.safety_settings = {
            genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT:
                genai.types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH:
                genai.types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT:
                genai.types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT:
                genai.types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }
        
        # Initialize model
        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config=self.generation_config,
            safety_settings=self.safety_settings
        )
        
        logger.info(f"LLM Service initialized with model: {self.model_name}")
    
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate response from LLM.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional generation parameters
        
        Returns:
            Generated text response
        """
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=kwargs.get('generation_config', self.generation_config),
                safety_settings=kwargs.get('safety_settings', self.safety_settings)
            )
            
            if response.text:
                logger.debug(f"Generated response ({len(response.text)} chars)")
                return response.text
            else:
                logger.warning("Empty response from LLM")
                return "I apologize, but I couldn't generate a response. Please try again."
        
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}", exc_info=True)
            return f"Error: {str(e)}"
    
    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """Generate with automatic retry on failure."""
        for attempt in range(max_retries):
            try:
                return self.generate(prompt, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    logger.error(f"Failed after {max_retries} attempts: {e}")
                    raise
                logger.warning(f"Retry {attempt + 1}/{max_retries} after error: {e}")
        
        return "Failed to generate response after multiple attempts."
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Chat with multi-turn conversation support.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
        
        Returns:
            Assistant's response
        """
        try:
            # Start chat session
            chat = self.model.start_chat(history=[])
            
            # Process message history
            for msg in messages[:-1]:  # All but last message
                if msg['role'] == 'user':
                    chat.send_message(msg['content'])
            
            # Send final message and get response
            if messages:
                last_message = messages[-1]
                if last_message['role'] == 'user':
                    response = chat.send_message(last_message['content'])
                    return response.text
            
            return "No messages to process."
        
        except Exception as e:
            logger.error(f"Chat error: {e}", exc_info=True)
            return f"Chat error: {str(e)}"


# Global LLM service instance
llm_service = LLMService()


# Convenience functions
def generate_text(prompt: str, **kwargs) -> str:
    """Generate text using global LLM service."""
    return llm_service.generate(prompt, **kwargs)


def chat(messages: List[Dict[str, str]]) -> str:
    """Chat using global LLM service."""
    return llm_service.chat(messages)


__all__ = ['LLMService', 'llm_service', 'generate_text', 'chat']

