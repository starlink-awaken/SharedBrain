#!/usr/bin/env python3
"""
HTTP API Client Example

Demonstrates how to interact with B-OS HTTP API.
"""

import asyncio
import json
import sys

# Using httpx for async HTTP (install: pip install httpx)
try:
    import httpx
except ImportError:
    print("❌ Please install httpx: pip install httpx")
    sys.exit(1)

# API Configuration
BASE_URL = "http://localhost:7420"  # Default B-OS API port
API_KEY = None  # Set if authentication required


class BOSClient:
    """B-OS HTTP API Client."""
    
    def __init__(self, base_url: str = BASE_URL, api_key: str = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.client = httpx.AsyncClient()
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def health_check(self) -> dict:
        """Check API health."""
        response = await self.client.get(f"{self.base_url}/health")
        return response.json()
    
    async def get_status(self) -> dict:
        """Get system status."""
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        response = await self.client.get(
            f"{self.base_url}/api/v1/status",
            headers=headers
        )
        return response.json()
    
    async def submit_task(self, task_type: str, payload: dict) -> dict:
        """Submit a task to the system."""
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        data = {
            "type": task_type,
            "payload": payload
        }
        response = await self.client.post(
            f"{self.base_url}/api/v1/tasks",
            json=data,
            headers=headers
        )
        return response.json()
    
    async def get_task(self, task_id: str) -> dict:
        """Get task status."""
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        response = await self.client.get(
            f"{self.base_url}/api/v1/tasks/{task_id}",
            headers=headers
        )
        return response.json()


async def main():
    """Run API client examples."""
    print("\n🌐 B-OS HTTP API Client Example\n")
    
    client = BOSClient()
    
    try:
        # Example 1: Health check
        print("1️⃣  Checking API health...")
        health = await client.health_check()
        print(f"   Status: {health.get('status', 'unknown')}")
        print(f"   Version: {health.get('version', 'unknown')}")
        
        # Example 2: Get system status
        print("\n2️⃣  Getting system status...")
        try:
            status = await client.get_status()
            print(f"   System: {status.get('status', 'unknown')}")
            print(f"   Uptime: {status.get('uptime', 'unknown')}s")
        except httpx.HTTPError as e:
            print(f"   ⚠️  Could not get status: {e}")
        
        # Example 3: Submit a task
        print("\n3️⃣  Submitting example task...")
        try:
            result = await client.submit_task(
                task_type="example",
                payload={"message": "Hello from API client!"}
            )
            task_id = result.get('task_id')
            print(f"   Task submitted: {task_id}")
            
            # Example 4: Check task status
            print("\n4️⃣  Checking task status...")
            task = await client.get_task(task_id)
            print(f"   Task status: {task.get('status', 'unknown')}")
            
        except httpx.HTTPError as e:
            print(f"   ⚠️  Could not submit task: {e}")
        
        print("\n✅ API client examples completed!")
        
    except httpx.ConnectError:
        print("\n❌ Error: Could not connect to B-OS API")
        print(f"   Make sure the server is running at {BASE_URL}")
        print("   Start with: ./bin/bos daemon start")
        return 1
    
    finally:
        await client.close()
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
