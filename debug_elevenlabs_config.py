import httpx
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ELEVENLABS_API_KEY")
BASE = "https://api.elevenlabs.io"

async def check_elevenlabs():
    if not API_KEY:
        print("Error: ELEVENLABS_API_KEY not found in .env")
        return

    headers = {"xi-api-key": API_KEY, "Content-Type": "application/json"}
    
    async with httpx.AsyncClient() as client:
        # Check agents
        print(f"Checking Agents for API Key: {API_KEY[:6]}...")
        resp = await client.get(f"{BASE}/v1/convai/agents", headers=headers)
        print(f"Agents status: {resp.status_code}")
        if resp.status_code == 200:
            agents = resp.json().get('agents', [])
            print(f"Agents count: {len(agents)}")
            for agent in agents:
                print(f"- {agent['name']} ({agent['agent_id']})")
        else:
            print(f"Error fetching agents: {resp.text}")
            
        # Check phone numbers
        print("\nChecking Phone Numbers...")
        resp = await client.get(f"{BASE}/v1/convai/phone-numbers", headers=headers)
        print(f"Phone numbers status: {resp.status_code}")
        if resp.status_code == 200:
            print(f"Phone numbers: {resp.json()}")
        else:
            print(f"Error fetching phone numbers: {resp.text}")

        # Check the specific agent ID user provided
        target_agent = os.getenv("ELEVENLABS_AGENT_ID_GODREJ")
        if target_agent:
            print(f"\nChecking target agent from .env: {target_agent}")
            resp = await client.get(f"{BASE}/v1/convai/agents/{target_agent}", headers=headers)
            print(f"Target agent status: {resp.status_code}")
            if resp.status_code != 200:
                print(f"Error: {resp.text}")

if __name__ == "__main__":
    asyncio.run(check_elevenlabs())
