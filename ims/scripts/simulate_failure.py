import asyncio
import random

import httpx


BASE = 'http://localhost:8000'


# 120 RDBMS signals
# Exceeds debounce threshold
RDBMS = [
    {
        'component_id': 'RDBMS_PRIMARY',

        'component_type': 'RDBMS',

        'error_code': 'OOM',

        'error_message': 'Out of memory'
    }
    for _ in range(120)
]


# 80 MCP signals
MCP = [
    {
        'component_id': 'MCP_HOST_01',

        'component_type': 'MCP',

        'error_code': 'CONN_REFUSED',

        'error_message': 'MCP unreachable',

        'latency_ms': random.randint(
            500,
            3000
        )
    }
    for _ in range(80)
]


ALL = RDBMS + MCP

random.shuffle(ALL)


async def run():

    async with httpx.AsyncClient() as client:

        for i, signal in enumerate(ALL):

            try:

                response = await client.post(
                    f'{BASE}/ingest/signal',
                    json=signal
                )

                print(
                    f'[{i+1}/{len(ALL)}] '
                    f'{response.status_code} '
                    f'{signal["component_id"]}'
                )

            except Exception as e:

                print(f'Error: {e}')

            # 20 signals/sec
            await asyncio.sleep(0.05)


if __name__ == '__main__':

    print(
        'Simulating '
        'RDBMS + MCP failure...'
    )

    asyncio.run(run())

    print('Done!')
