import asyncio
import httpx
import random

BASE = "http://localhost:8000"

RDBMS = [{"component_id": "RDBMS_PRIMARY", "component_type": "RDBMS",
          "error_code": "OOM", "error_message": "Out of memory"} for _ in range(120)]

MCP = [{"component_id": "MCP_HOST_01", "component_type": "MCP",
        "error_code": "CONN_REFUSED", "error_message": "MCP unreachable",
        "latency_ms": random.randint(500, 3000)} for _ in range(80)]

ALL = RDBMS + MCP
random.shuffle(ALL)

async def run():
    print(f"Sending {len(ALL)} signals...")
    async with httpx.AsyncClient() as client:
        for i, signal in enumerate(ALL):
            try:
                r = await client.post(f"{BASE}/ingest/signal", json=signal, timeout=5)
                print(f"[{i+1}/{len(ALL)}] {r.status_code} - {signal['component_id']}")
            except Exception as e:
                print(f"Error: {e}")
            await asyncio.sleep(0.05)
    print("Done! Check your dashboard.")

if __name__ == "__main__":
    print("Simulating RDBMS + MCP failure...")
    asyncio.run(run())
