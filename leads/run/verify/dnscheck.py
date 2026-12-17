import asyncio, json, sys, httpx
async def main():
    recs = [json.loads(l) for l in open('guess_in.jsonl')]
    doms = sorted({r['domain'] for r in recs}); res = {}
    sem = asyncio.Semaphore(25)
    async with httpx.AsyncClient(timeout=15) as cl:
        async def q(d):
            async with sem:
                for _ in range(3):
                    try:
                        j = (await cl.get('https://dns.google/resolve', params={'name': d, 'type': 'A'})).json()
                        res[d] = j.get('Status') == 0 and bool(j.get('Answer')); return
                    except Exception: await asyncio.sleep(1)
                res[d] = None
        await asyncio.gather(*[q(d) for d in doms])
    with open('guess_live.jsonl', 'w') as f:
        for r in recs:
            if res.get(r['domain']): f.write(json.dumps(r) + '\n')
    print(len(doms), 'domains', sum(1 for v in res.values() if v), 'exist', sum(1 for v in res.values() if v is None), 'errors')
asyncio.run(main())
