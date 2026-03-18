"""
Web Source Connector - Fetches content from web URLs
Implements adaptive fetching with timeout, retries, and error handling
"""
import asyncio
from dataclasses import dataclass

import httpx

try:
    from ..connectors import ISourceConnector, RawContent
except ImportError:
    from organs.D_Harvest.sources.connectors import ISourceConnector, RawContent


@dataclass
class WebSourceConfig:
    """Web source configuration"""
    url: str
    timeout: float = 10.0
    max_retries: int = 3
    retry_delay: float = 1.0
    user_agent: str = "Mozilla/5.0 (compatible; BOS-Harvest/1.0)"
    max_size: int = 10_000_000  # 10MB limit


class WebSourceConnector(ISourceConnector):
    """Fetches web content with adaptive error handling"""

    def __init__(self, config: WebSourceConfig):
        self.config = config

    async def fetch(self) -> RawContent:
        """Fetch content from configured URL with retry logic"""
        last_error = None

        for attempt in range(self.config.max_retries):
            try:
                async with httpx.AsyncClient(
                    timeout=self.config.timeout,
                    follow_redirects=True,
                    headers={"User-Agent": self.config.user_agent}
                ) as client:
                    response = await client.get(self.config.url)

                    # Check content size
                    content_length = len(response.content)
                    if content_length > self.config.max_size:
                        raise ValueError(
                            f"Content too large: {content_length} > {self.config.max_size}"
                        )

                    return RawContent(
                        uri=self.config.url,
                        data=response.content,
                        content_type=response.headers.get("content-type", "text/plain"),
                        metadata={
                            "status_code": response.status_code,
                            "content_length": content_length,
                            "final_url": str(response.url),
                            "attempt": attempt + 1
                        }
                    )

            except httpx.TimeoutException as e:
                last_error = e
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(self.config.retry_delay * (2 ** attempt))
                continue

            except httpx.HTTPStatusError as e:
                # Don't retry client errors (4xx)
                if e.response.status_code < 500:
                    raise
                last_error = e
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(self.config.retry_delay * (2 ** attempt))
                continue

            except Exception as e:  # noqa: BLE001
                last_error = e
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(self.config.retry_delay * (2 ** attempt))
                continue

        # All retries exhausted
        raise ConnectionError(
            f"Failed to fetch {self.config.url} after {self.config.max_retries} attempts"
        ) from last_error

    async def health_check(self) -> bool:
        """Check if the web source is accessible"""
        try:
            async with httpx.AsyncClient(
                timeout=5.0,
                follow_redirects=True
            ) as client:
                response = await client.head(self.config.url)
                return response.status_code < 500
        except Exception:  # noqa: BLE001
            return False

    @property
    def source_id(self) -> str:
        """Return source identifier"""
        # Generate source ID from URL
        from hashlib import sha256
        url_hash = sha256(self.config.url.encode()).hexdigest()[:16]
        return f"web_{url_hash}"
