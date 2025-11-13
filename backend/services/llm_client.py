from google import genai
from google.genai import types
import asyncio
from typing import AsyncIterator, Optional
from backend.core.config import get_settings

settings = get_settings()


class LLMClient:
    """Async LLM client using Gemini for chat completions"""
    
    def __init__(self):
        if not settings.google_api_key:
            raise ValueError("Google API key not configured")
        
        self.client = genai.Client(api_key=settings.google_api_key)
        self.model = settings.default_llm_model
        self.max_tokens = settings.max_tokens
        self.temperature = settings.temperature
    
    async def generate(self, prompt: str, max_retries: int = 3) -> str:
        """
        Generate a response from the LLM
        Includes retry logic for robustness
        """
        for attempt in range(max_retries):
            try:
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=self.temperature,
                        max_output_tokens=self.max_tokens,
                    )
                )
                
                return response.text
                
            except Exception as e:
                if attempt == max_retries - 1:
                    raise Exception(f"LLM generation failed after {max_retries} attempts: {e}")
                await asyncio.sleep(2 ** attempt)
        
        return "Error: Could not generate response"
    
    async def generate_stream(self, prompt: str) -> AsyncIterator[str]:
        """
        Generate a streaming response from the LLM
        Yields chunks of text as they're generated
        """
        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content_stream,
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=self.temperature,
                    max_output_tokens=self.max_tokens,
                )
            )
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
                    
        except Exception as e:
            yield f"Error: {str(e)}"
