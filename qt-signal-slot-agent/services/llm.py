import os
import logging
import socket
from typing import Optional
from dotenv import load_dotenv

logger = logging.getLogger("qt_signal_slot_agent.services.llm")

# Load environment variables just in case this service is imported outside the main entrypoint
load_dotenv()

# Set a global default socket timeout (in seconds) to prevent infinite hangs in third-party libraries
socket.setdefaulttimeout(15.0)

class LLMService:
    """Service to interact with LLM providers (OpenAI or Gemini).
    
    Provides a unified interface for generating text from prompts.
    """
    
    def __init__(self) -> None:
        self.provider: str = os.getenv("LLM_PROVIDER", "").lower()
        self.openai_key: Optional[str] = os.getenv("OPENAI_API_KEY")
        self.gemini_key: Optional[str] = os.getenv("GEMINI_API_KEY")
        
        # Auto-detect provider if not explicitly configured or configured invalidly
        if self.provider not in ("openai", "gemini"):
            if self.gemini_key:
                self.provider = "gemini"
            elif self.openai_key:
                self.provider = "openai"
            else:
                self.provider = "openai"  # Default fallback
                logger.warning("No API key configured for OpenAI or Gemini. Defaulting provider to 'openai'.")
        
        self.openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        
        # Lazy clients
        self._openai_client = None
        self._gemini_client = None
        self._genai_v2: bool = False
        
        logger.info(f"LLM Service initialized. Selected provider: {self.provider}")

    def _get_openai_client(self):
        if not self._openai_client:
            if not self.openai_key:
                raise ValueError("OPENAI_API_KEY is not set in environment variables.")
            from openai import OpenAI
            self._openai_client = OpenAI(api_key=self.openai_key, timeout=15.0)
        return self._openai_client

    def _get_gemini_client(self):
        if not self._gemini_client:
            if not self.gemini_key:
                raise ValueError("GEMINI_API_KEY is not set in environment variables.")
            
            # Attempt to use the new google-genai library
            try:
                from google import genai
                self._gemini_client = genai.Client(api_key=self.gemini_key, http_options={'timeout': 15.0})
                self._genai_v2 = True
                logger.debug("Successfully imported and initialized google-genai SDK Client.")
            except ImportError:
                # Fallback to the legacy google-generativeai library
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=self.gemini_key)
                    self._gemini_client = genai
                    self._genai_v2 = False
                    logger.debug("Successfully imported and initialized legacy google-generativeai SDK.")
                except ImportError:
                    raise ImportError(
                        "Neither 'google-genai' nor 'google-generativeai' is installed. "
                        "Please install google-genai to use Gemini."
                    )
        return self._gemini_client

    def generate_text(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """Generates text from a prompt, using the configured provider.
        
        Args:
            prompt: The user prompt to send to the model.
            system_instruction: Optional system instruction/system prompt.
            
        Returns:
            The generated text response.
        """
        logger.info(f"Generating content using model provider: {self.provider}")
        try:
            if self.provider == "gemini":
                client = self._get_gemini_client()
                if self._genai_v2:
                    # New google-genai library
                    from google.genai import types
                    config = types.GenerateContentConfig()
                    if system_instruction:
                        config.system_instruction = system_instruction
                    
                    response = client.models.generate_content(
                        model=self.gemini_model,
                        contents=prompt,
                        config=config
                    )
                    return response.text or ""
                else:
                    # Legacy google-generativeai library
                    # The legacy client expects system_instruction on model creation or config
                    model = client.GenerativeModel(
                        model_name=self.gemini_model,
                        generation_config=client.GenerationConfig(temperature=0.2)
                    )
                    
                    # For legacy client, system instruction can be passed in constructor
                    if system_instruction:
                        model = client.GenerativeModel(
                            model_name=self.gemini_model,
                            system_instruction=system_instruction,
                            generation_config=client.GenerationConfig(temperature=0.2)
                        )
                    
                    response = model.generate_content(prompt)
                    return response.text or ""
            else:
                # OpenAI implementation
                client = self._get_openai_client()
                messages = []
                if system_instruction:
                    messages.append({"role": "system", "content": system_instruction})
                messages.append({"role": "user", "content": prompt})
                
                response = client.chat.completions.create(
                    model=self.openai_model,
                    messages=messages,
                    temperature=0.2
                )
                content = response.choices[0].message.content
                return content or ""
                
        except Exception as e:
            logger.error(f"Error generating text from LLM ({self.provider}): {e}", exc_info=True)
            raise RuntimeError(f"LLM Generation failed: {e}") from e
