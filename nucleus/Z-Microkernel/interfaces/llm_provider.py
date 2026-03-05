"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "SharedBrain B-OS LLM Provider Abstraction Layer"
Tags:
- llm
- provider
- abstraction
- ollama
- openai
---
"""

"""
LLM Provider Abstraction Layer for SharedBrain B-OS

This module provides a unified interface for interacting with various LLM backends,
including local Ollama instances and cloud-based OpenAI API. It implements the
factory pattern for dynamic provider registration and standardized response format.

Usage Example:
    >>> from llm_provider import LLMProviderFactory, LLMResponse
    >>> 
    >>> # Create provider via factory
    >>> factory = LLMProviderFactory()
    >>> factory.register("ollama", OllamaProvider)
    >>> provider = factory.create("ollama", model="llama3.2", base_url="http://localhost:11434")
    >>> 
    >>> # Generate response
    >>> response = provider.generate("Hello, how are you?", max_tokens=100)
    >>> print(response.text)
    >>> 
    >>> # Health check
    >>> if provider.health_check():
    ...     print("Provider is healthy")
"""

import json
import re
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar


@dataclass
class LLMResponse:
    """
    Standardized response format for all LLM providers.
    
    Attributes:
        text: The generated text response from the LLM
        tokens_used: Number of tokens consumed in the request
        latency_ms: Request latency in milliseconds
        provider: Name of the provider that generated this response
        model: Name of the model used for generation
        request_id: Unique identifier for this request
        metadata: Additional provider-specific metadata
        finish_reason: Reason why generation stopped (e.g., 'stop', 'length')
    """
    text: str
    tokens_used: int
    latency_ms: float
    provider: str
    model: str
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: dict[str, Any] = field(default_factory=dict)
    finish_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert response to dictionary format."""
        return {
            "text": self.text,
            "tokens_used": self.tokens_used,
            "latency_ms": self.latency_ms,
            "provider": self.provider,
            "model": self.model,
            "request_id": self.request_id,
            "metadata": self.metadata,
            "finish_reason": self.finish_reason,
        }


@dataclass
class LLMConfig:
    """
    Configuration for LLM providers.
    
    Attributes:
        model: Model identifier (e.g., 'llama3.2', 'gpt-4')
        base_url: Base URL for the API endpoint
        api_key: API key for authentication (if required)
        timeout: Request timeout in seconds
        temperature: Sampling temperature (0.0 - 2.0)
        max_tokens: Maximum tokens to generate
        top_p: Nucleus sampling parameter
        frequency_penalty: Frequency penalty (-2.0 - 2.0)
        presence_penalty: Presence penalty (-2.0 - 2.0)
        extra_params: Additional provider-specific parameters
    """
    model: str = "llama3.2"
    base_url: str = "http://localhost:11434"
    api_key: str = ""
    timeout: float = 30.0
    temperature: float = 0.7
    max_tokens: int = 500
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    extra_params: dict[str, Any] = field(default_factory=dict)


class LLMProvider(ABC):
    """
    Abstract base class for all LLM providers.
    
    This class defines the standard interface that all LLM implementations must follow,
    ensuring consistent behavior across different backends (Ollama, OpenAI, etc.).
    
    Attributes:
        config: LLMConfig instance containing provider configuration
        provider_name: Class-level identifier for the provider type
    """
    
    provider_name: ClassVar[str] = "base"
    
    def __init__(self, config: LLMConfig | None = None, **kwargs):
        """
        Initialize the LLM provider.
        
        Args:
            config: LLMConfig instance, or None to create from kwargs
            **kwargs: Configuration parameters if config is not provided
        """
        if config is None:
            config = LLMConfig(**kwargs)
        self.config = config
        self._initialized = False
    
    @abstractmethod
    def generate(
        self, 
        prompt: str, 
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """
        Generate text completion from the LLM.
        
        Args:
            prompt: The user prompt to send to the model
            system_prompt: Optional system instructions for the model
            max_tokens: Maximum tokens to generate (overrides config if provided)
            temperature: Sampling temperature (overrides config if provided)
            
        Returns:
            LLMResponse containing the generated text and metadata
            
        Raises:
            ConnectionError: If unable to connect to the provider
            TimeoutError: If the request times out
            RuntimeError: If the provider returns an error
        """
        pass
    
    @abstractmethod
    def health_check(self) -> bool:
        """
        Check if the provider is healthy and accessible.
        
        Returns:
            True if the provider is healthy, False otherwise
        """
        pass
    
    @abstractmethod
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate the number of tokens in the given text.
        
        This is a rough estimation. For precise counts, use the provider's
        native tokenizer when available.
        
        Args:
            text: The text to estimate token count for
            
        Returns:
            Estimated number of tokens
        """
        pass
    
    def initialize(self) -> None:
        """
        Initialize the provider connection.
        
        This method should be called before using the provider.
        Subclasses can override to perform provider-specific initialization.
        """
        self._initialized = True
    
    def shutdown(self) -> None:
        """
        Cleanup provider resources.
        
        Subclasses should override to release any resources held by the provider.
        """
        self._initialized = False
    
    def _estimate_tokens_generic(self, text: str, chars_per_token: int = 4) -> int:
        """
        Generic token estimation based on character count.
        
        This is a fallback method for providers without native tokenizers.
        Roughly assumes ~4 characters per token for English text.
        
        Args:
            text: The text to estimate
            chars_per_token: Average characters per token (default 4)
            
        Returns:
            Estimated token count
        """
        if not text:
            return 0
        return max(1, len(text) // chars_per_token)


class OllamaProvider(LLMProvider):
    """
    LLM Provider for local Ollama instances.
    
    This provider connects to a locally running Ollama server for model inference.
    Supports all models available through Ollama (Llama, Mistral, CodeLlama, etc.)
    
    Example:
        >>> provider = OllamaProvider(
        ...     model="llama3.2",
        ...     base_url="http://localhost:11434",
        ...     temperature=0.8
        ... )
        >>> response = provider.generate("Explain quantum computing")
        >>> print(response.text)
    """
    
    provider_name: ClassVar[str] = "ollama"
    DEFAULT_BASE_URL: ClassVar[str] = "http://localhost:11434"
    
    def __init__(self, config: LLMConfig | None = None, **kwargs):
        """
        Initialize Ollama provider.
        
        Args:
            config: LLMConfig instance, or None to create from kwargs
            **kwargs: Configuration parameters (model, base_url, temperature, etc.)
        """
        super().__init__(config, **kwargs)
        self._session = None
        self._base_url = self.config.base_url.rstrip("/")
        if not self._base_url:
            self._base_url = self.DEFAULT_BASE_URL
    
    def initialize(self) -> None:
        """Initialize HTTP session for Ollama API."""
        try:
            import requests
            self._session = requests.Session()
            self._session.headers.update({
                "Content-Type": "application/json",
            })
            self._initialized = True
        except ImportError:
            raise RuntimeError(
                "OllamaProvider requires 'requests' package. "
                "Install with: pip install requests"
            )
    
    def shutdown(self) -> None:
        """Close HTTP session."""
        if self._session:
            self._session.close()
            self._session = None
        self._initialized = False
    
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """
        Generate text using Ollama API.
        
        Args:
            prompt: User prompt
            system_prompt: System instructions
            max_tokens: Max tokens (uses config.default if None)
            temperature: Temperature (uses config value if None)
            
        Returns:
            LLMResponse with generated text
        """
        if not self._initialized:
            self.initialize()
        
        import requests
        
        max_tokens = max_tokens or self.config.max_tokens
        temperature = temperature if temperature is not None else self.config.temperature
        
        url = f"{self._base_url}/api/generate"
        
        payload = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "top_p": self.config.top_p,
            },
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        # Merge extra params
        if self.config.extra_params:
            payload["options"].update(self.config.extra_params)
        
        start_time = time.time()
        
        try:
            response = self._session.post(
                url,
                json=payload,
                timeout=self.config.timeout,
            )
            response.raise_for_status()
            data = response.json()
            
            latency_ms = (time.time() - start_time) * 1000
            
            # Extract token count from Ollama response
            eval_count = data.get("eval_count", 0)
            prompt_eval_count = data.get("prompt_eval_count", 0)
            total_tokens = eval_count + prompt_eval_count
            
            return LLMResponse(
                text=data.get("response", "").strip(),
                tokens_used=total_tokens or self.estimate_tokens(prompt) + max_tokens,
                latency_ms=latency_ms,
                provider=self.provider_name,
                model=self.config.model,
                finish_reason="stop" if data.get("done", False) else "",
                metadata={
                    "total_duration_ms": data.get("total_duration", 0) / 1e6,
                    "load_duration_ms": data.get("load_duration", 0) / 1e6,
                    "prompt_eval_count": prompt_eval_count,
                    "eval_count": eval_count,
                },
            )
            
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(f"Cannot connect to Ollama at {self._base_url}: {e}")
        except requests.exceptions.Timeout:
            raise TimeoutError(f"Ollama request timed out after {self.config.timeout}s")
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"Ollama API error: {e}")
    
    def health_check(self) -> bool:
        """
        Check if Ollama server is running and model is available.
        
        Returns:
            True if Ollama is accessible and model exists
        """
        if not self._initialized:
            try:
                self.initialize()
            except RuntimeError:
                return False
        
        import requests
        
        try:
            # Check if server is up
            response = self._session.get(
                f"{self._base_url}/api/tags",
                timeout=5.0,
            )
            if response.status_code != 200:
                return False
            
            # Check if model exists
            data = response.json()
            models = [m.get("name", "") for m in data.get("models", [])]
            return self.config.model in models
            
        except (requests.exceptions.RequestException, Exception):
            return False
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count using a rough approximation.
        
        Ollama doesn't provide a native tokenizer endpoint, so we use
        a character-based estimate (~4 chars per token).
        
        Args:
            text: Text to estimate
            
        Returns:
            Estimated token count
        """
        return self._estimate_tokens_generic(text, chars_per_token=4)
    
    def list_models(self) -> list[str]:
        """
        List available models on the Ollama server.
        
        Returns:
            List of model names
        """
        if not self._initialized:
            self.initialize()
        
        import requests
        
        try:
            response = self._session.get(
                f"{self._base_url}/api/tags",
                timeout=5.0,
            )
            response.raise_for_status()
            data = response.json()
            return [m.get("name", "") for m in data.get("models", [])]
        except requests.exceptions.RequestException:
            return []


class OpenAIProvider(LLMProvider):
    """
    LLM Provider for OpenAI-compatible APIs.
    
    This provider supports OpenAI's official API as well as compatible endpoints
    (Azure OpenAI, LocalAI, etc.). Acts as a cloud fallback when local Ollama
    is unavailable or insufficient.
    
    Example:
        >>> provider = OpenAIProvider(
        ...     model="gpt-4",
        ...     api_key="sk-...",
        ...     temperature=0.7
        ... )
        >>> response = provider.generate("Explain quantum computing")
        >>> print(response.text)
    """
    
    provider_name: ClassVar[str] = "openai"
    DEFAULT_BASE_URL: ClassVar[str] = "https://api.openai.com/v1"
    
    def __init__(self, config: LLMConfig | None = None, **kwargs):
        """
        Initialize OpenAI provider.
        
        Args:
            config: LLMConfig instance, or None to create from kwargs
            **kwargs: Configuration parameters (model, api_key, base_url, etc.)
        """
        super().__init__(config, **kwargs)
        self._client = None
        self._base_url = self.config.base_url or self.DEFAULT_BASE_URL
    
    def initialize(self) -> None:
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            
            client_kwargs = {
                "base_url": self._base_url,
                "timeout": self.config.timeout,
            }
            
            if self.config.api_key:
                client_kwargs["api_key"] = self.config.api_key
            
            self._client = OpenAI(**client_kwargs)
            self._initialized = True
            
        except ImportError:
            raise RuntimeError(
                "OpenAIProvider requires 'openai' package. "
                "Install with: pip install openai"
            )
    
    def shutdown(self) -> None:
        """Cleanup OpenAI client."""
        self._client = None
        self._initialized = False
    
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """
        Generate text using OpenAI API.
        
        Args:
            prompt: User prompt
            system_prompt: System instructions
            max_tokens: Max tokens (uses config.default if None)
            temperature: Temperature (uses config value if None)
            
        Returns:
            LLMResponse with generated text
        """
        if not self._initialized:
            self.initialize()
        
        max_tokens = max_tokens or self.config.max_tokens
        temperature = temperature if temperature is not None else self.config.temperature
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        completion_kwargs = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": self.config.top_p,
            "frequency_penalty": self.config.frequency_penalty,
            "presence_penalty": self.config.presence_penalty,
        }
        
        # Merge extra params
        if self.config.extra_params:
            completion_kwargs.update(self.config.extra_params)
        
        start_time = time.time()
        
        try:
            response = self._client.chat.completions.create(**completion_kwargs)
            
            latency_ms = (time.time() - start_time) * 1000
            
            choice = response.choices[0]
            usage = response.usage
            
            return LLMResponse(
                text=choice.message.content or "",
                tokens_used=usage.total_tokens if usage else 0,
                latency_ms=latency_ms,
                provider=self.provider_name,
                model=response.model,
                finish_reason=choice.finish_reason or "",
                metadata={
                    "prompt_tokens": usage.prompt_tokens if usage else 0,
                    "completion_tokens": usage.completion_tokens if usage else 0,
                    "system_fingerprint": response.system_fingerprint or "",
                },
            )
            
        except Exception as e:
            error_msg = str(e).lower()
            if "connection" in error_msg:
                raise ConnectionError(f"Cannot connect to OpenAI API: {e}")
            elif "timeout" in error_msg:
                raise TimeoutError(f"OpenAI API request timed out: {e}")
            else:
                raise RuntimeError(f"OpenAI API error: {e}")
    
    def health_check(self) -> bool:
        """
        Check if OpenAI API is accessible.
        
        Returns:
            True if API key is valid and API is accessible
        """
        if not self._initialized:
            try:
                self.initialize()
            except RuntimeError:
                return False
        
        try:
            # Make a minimal API call to verify credentials
            models = self._client.models.list()
            return True
        except Exception:
            return False
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate token count using OpenAI's tiktoken when available.
        
        Falls back to character-based estimate if tiktoken is not installed
        or model encoding is not available.
        
        Args:
            text: Text to estimate
            
        Returns:
            Estimated token count
        """
        if not text:
            return 0
        
        try:
            import tiktoken
            
            # Try to get encoding for the model
            try:
                encoding = tiktoken.encoding_for_model(self.config.model)
            except KeyError:
                # Fallback to cl100k_base for unknown models
                encoding = tiktoken.get_encoding("cl100k_base")
            
            return len(encoding.encode(text))
            
        except ImportError:
            # Fallback to generic estimate
            return self._estimate_tokens_generic(text, chars_per_token=4)
    
    def list_models(self) -> list[str]:
        """
        List available models from OpenAI API.
        
        Returns:
            List of model IDs
        """
        if not self._initialized:
            self.initialize()
        
        try:
            models = self._client.models.list()
            return [m.id for m in models.data]
        except Exception:
            return []


class LLMProviderFactory:
    """
    Factory for creating LLM provider instances.
    
    This factory implements the factory pattern, allowing dynamic registration
    of new providers and centralized provider creation with configuration.
    
    Example:
        >>> # Register built-in providers
        >>> factory = LLMProviderFactory()
        >>> factory.register("ollama", OllamaProvider)
        >>> factory.register("openai", OpenAIProvider)
        >>> 
        >>> # Create provider instance
        >>> provider = factory.create("ollama", model="llama3.2")
        >>> 
        >>> # List registered providers
        >>> print(factory.list_providers())  # ['ollama', 'openai']
        >>> 
        >>> # Register custom provider
        >>> factory.register("custom", MyCustomProvider)
    """
    
    def __init__(self):
        """Initialize factory with empty registry."""
        self._providers: dict[str, type[LLMProvider]] = {}
        self._register_builtin_providers()
    
    def _register_builtin_providers(self) -> None:
        """Register built-in providers automatically."""
        self.register("ollama", OllamaProvider)
        self.register("openai", OpenAIProvider)
    
    def register(
        self, 
        name: str, 
        provider_class: type[LLMProvider],
        allow_override: bool = False,
    ) -> None:
        """
        Register a provider class with the factory.
        
        Args:
            name: Unique identifier for the provider
            provider_class: Class inheriting from LLMProvider
            allow_override: If False, raises error if name already registered
            
        Raises:
            ValueError: If provider name already exists and allow_override is False
            TypeError: If provider_class doesn't inherit from LLMProvider
        """
        if not issubclass(provider_class, LLMProvider):
            raise TypeError(
                f"Provider class must inherit from LLMProvider, "
                f"got {provider_class.__name__}"
            )
        
        if name in self._providers and not allow_override:
            raise ValueError(
                f"Provider '{name}' is already registered. "
                f"Use allow_override=True to replace."
            )
        
        self._providers[name] = provider_class
    
    def create(
        self, 
        name: str, 
        config: LLMConfig | dict | None = None,
        **kwargs,
    ) -> LLMProvider:
        """
        Create a provider instance.
        
        Args:
            name: Registered provider name
            config: Optional LLMConfig instance or dict with config values
            **kwargs: Configuration parameters passed to provider
            
        Returns:
            Initialized provider instance
            
        Raises:
            KeyError: If provider name is not registered
        """
        if name not in self._providers:
            available = ", ".join(self.list_providers())
            raise KeyError(
                f"Unknown provider '{name}'. "
                f"Available providers: {available}"
            )
        
        provider_class = self._providers[name]
        
        # Convert dict to LLMConfig if needed
        if isinstance(config, dict):
            config = LLMConfig(**config)
        
        instance = provider_class(config=config, **kwargs)
        return instance
    
    def unregister(self, name: str) -> None:
        """
        Unregister a provider.
        
        Args:
            name: Provider name to remove
        """
        if name in self._providers:
            del self._providers[name]
    
    def list_providers(self) -> list[str]:
        """
        List all registered provider names.
        
        Returns:
            Sorted list of provider names
        """
        return sorted(self._providers.keys())
    
    def get_provider_class(self, name: str) -> type[LLMProvider]:
        """
        Get the provider class without creating an instance.
        
        Args:
            name: Provider name
            
        Returns:
            Provider class
            
        Raises:
            KeyError: If provider not found
        """
        if name not in self._providers:
            raise KeyError(f"Provider '{name}' not found")
        return self._providers[name]
    
    def is_registered(self, name: str) -> bool:
        """
        Check if a provider is registered.
        
        Args:
            name: Provider name to check
            
        Returns:
            True if provider is registered
        """
        return name in self._providers
    
    def clear(self) -> None:
        """Clear all registered providers."""
        self._providers.clear()


class LLMRouter:
    """
    Router for managing multiple LLM providers with fallback.
    
    This class provides intelligent routing between providers, supporting
    health-based fallback, load balancing, and provider selection based
    on capabilities.
    
    Example:
        >>> router = LLMRouter()
        >>> 
        >>> # Add providers with priority
        >>> router.add_provider("ollama", ollama_config, priority=1)
        >>> router.add_provider("openai", openai_config, priority=2)
        >>> 
        >>> # Generate with automatic fallback
        >>> response = router.generate("Hello!")
        >>> 
        >>> # Check provider health
        >>> healthy = router.get_healthy_providers()
    """
    
    def __init__(self, factory: LLMProviderFactory | None = None):
        """
        Initialize router.
        
        Args:
            factory: Optional factory instance, creates default if None
        """
        self._factory = factory or LLMProviderFactory()
        self._providers: dict[str, tuple[LLMProvider, int]] = {}  # name -> (instance, priority)
        self._default_provider: str | None = None
    
    def add_provider(
        self,
        name: str,
        config: LLMConfig | None = None,
        priority: int = 1,
        **kwargs,
    ) -> LLMProvider:
        """
        Add a provider to the router.
        
        Args:
            name: Provider name (must be registered in factory)
            config: Provider configuration
            priority: Priority level (lower = higher priority)
            **kwargs: Additional config parameters
            
        Returns:
            Created provider instance
        """
        provider = self._factory.create(name, config=config, **kwargs)
        self._providers[name] = (provider, priority)
        
        # Set as default if first provider
        if self._default_provider is None:
            self._default_provider = name
        
        return provider
    
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
        fallback: bool = True,
    ) -> LLMResponse:
        """
        Generate text using available providers with fallback.
        
        Attempts providers in priority order, falling back to next
        provider if one fails (and fallback=True).
        
        Args:
            prompt: User prompt
            system_prompt: System instructions
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            fallback: Whether to try other providers on failure
            
        Returns:
            LLMResponse from first successful provider
            
        Raises:
            RuntimeError: If all providers fail
        """
        # Sort providers by priority
        sorted_providers = sorted(
            self._providers.items(),
            key=lambda x: x[1][1],
        )
        
        last_error: Exception | None = None
        
        for name, (provider, _) in sorted_providers:
            try:
                # Check health before using
                if not provider.health_check():
                    continue
                
                return provider.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                
            except Exception as e:
                last_error = e
                if not fallback:
                    break
                continue
        
        if last_error:
            raise RuntimeError(f"All providers failed. Last error: {last_error}")
        raise RuntimeError("No healthy providers available")
    
    def get_healthy_providers(self) -> list[str]:
        """
        Get list of healthy provider names.
        
        Returns:
            List of provider names that pass health check
        """
        healthy = []
        for name, (provider, _) in self._providers.items():
            try:
                if provider.health_check():
                    healthy.append(name)
            except Exception:
                pass
        return healthy
    
    def health_check_all(self) -> dict[str, bool]:
        """
        Run health check on all providers.
        
        Returns:
            Dictionary mapping provider names to health status
        """
        return {
            name: provider.health_check()
            for name, (provider, _) in self._providers.items()
        }
    
    def remove_provider(self, name: str) -> None:
        """
        Remove a provider from the router.
        
        Args:
            name: Provider name to remove
        """
        if name in self._providers:
            provider, _ = self._providers[name]
            provider.shutdown()
            del self._providers[name]
            
            if self._default_provider == name:
                self._default_provider = None
    
    def shutdown_all(self) -> None:
        """Shutdown all providers."""
        for provider, _ in self._providers.values():
            provider.shutdown()
        self._providers.clear()
        self._default_provider = None


# Usage Examples
if __name__ == "__main__":
    """
    Example usage demonstrating the LLM Provider abstraction layer.
    
    Run with: python llm_provider.py
    """
    
    print("=" * 60)
    print("LLM Provider Abstraction Layer - Usage Examples")
    print("=" * 60)
    
    # Example 1: Basic Factory Usage
    print("\n1. Factory Pattern - Creating Providers")
    print("-" * 40)
    
    factory = LLMProviderFactory()
    print(f"Registered providers: {factory.list_providers()}")
    
    # Example 2: Ollama Provider Configuration
    print("\n2. Ollama Provider Configuration")
    print("-" * 40)
    
    ollama_config = LLMConfig(
        model="llama3.2",
        base_url="http://localhost:11434",
        temperature=0.8,
        max_tokens=500,
    )
    print(f"Config: model={ollama_config.model}, temp={ollama_config.temperature}")
    
    # Example 3: OpenAI Provider Configuration
    print("\n3. OpenAI Provider Configuration")
    print("-" * 40)
    
    openai_config = LLMConfig(
        model="gpt-4",
        api_key="${OPENAI_API_KEY}",  # Use env var in production
        temperature=0.7,
        max_tokens=1000,
    )
    print(f"Config: model={openai_config.model}, temp={openai_config.temperature}")
    
    # Example 4: Custom Provider Registration
    print("\n4. Custom Provider Registration")
    print("-" * 40)
    
    class MockProvider(LLMProvider):
        """Mock provider for testing."""
        provider_name = "mock"
        
        def generate(self, prompt: str, system_prompt: str = "",
                    max_tokens: int | None = None, temperature: float | None = None) -> LLMResponse:
            return LLMResponse(
                text=f"Mock response to: {prompt[:20]}...",
                tokens_used=10,
                latency_ms=100.0,
                provider="mock",
                model="mock-model",
            )
        
        def health_check(self) -> bool:
            return True
        
        def estimate_tokens(self, text: str) -> int:
            return len(text) // 4
    
    factory.register("mock", MockProvider)
    print(f"After registration: {factory.list_providers()}")
    
    # Example 5: Router with Fallback
    print("\n5. Router with Fallback Support")
    print("-" * 40)
    
    router = LLMRouter(factory)
    print("Router initialized (providers would be added here)")
    print("Priority-based routing with automatic health-based fallback")
    
    # Example 6: Token Estimation
    print("\n6. Token Estimation")
    print("-" * 40)
    
    test_text = "Hello, this is a test message for token estimation."
    provider = MockProvider()
    estimated = provider.estimate_tokens(test_text)
    print(f"Text: '{test_text}'")
    print(f"Estimated tokens: {estimated}")
    
    print("\n" + "=" * 60)
    print("Examples complete. Import and use in your application:")
    print("  from llm_provider import LLMProviderFactory, OllamaProvider")
    print("=" * 60)
