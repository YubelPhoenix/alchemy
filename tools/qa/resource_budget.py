#!/usr/bin/env python3
"""Resource-budget report. usage: resource_budget.py ROM.gba [flag_registry.json]
Evidence: static (reads ROM bytes + registry). Reports headroom against hard GBA/engine limits."""
import json, sys
from pathlib import Path
rom = Path(sys.argv[1]).read_bytes(); n = len(rom)
LIM = 32 * 1024 * 1024
end = n
while end > 0 and rom[end - 1] in (0xFF, 0x00): end -= 1
rep = {'rom_bytes': n, 'rom_limit_bytes': LIM, 'rom_pct_of_limit': round(100 * n / LIM, 2),
       'used_bytes_excl_trailing_padding': end, 'free_to_32MiB': LIM - end}
if len(sys.argv) > 2:
    r = json.load(open(sys.argv[2])); a = r.get('allocations', {}); rg = r.get('ranges', r.get('flags', []))
    lo, hi = 0xa0d, 0xee1; zone = hi - lo + 1
    named = {int(k, 16) for k in a}; ranged = set()
    for x in rg: ranged |= set(range(int(str(x['first']), 16) if isinstance(x['first'], str) else x['first'], (int(str(x['last']), 16) if isinstance(x['last'], str) else x['last']) + 1))
    used = {f for f in named | ranged if lo <= f <= hi}
    rep['flags'] = {'total_12bit': 4096, 'ashfall_zone': zone, 'zone_used': len(used), 'zone_free': zone - len(used),
                    'named_allocations': len(named), 'existing_unnamed_needing_review': len(r.get('existing_unnamed', {}))}
print(json.dumps(rep, indent=1))
