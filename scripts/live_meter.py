"""Render Claude Code status telemetry without network calls or storage."""
import json, sys, math

def obj(value):
    return value if isinstance(value, dict) else {}

def number(value):
    return value if type(value) in (int, float) and math.isfinite(value) and value >= 0 else None

def fmt(value):
    return 'n/a' if value is None else f'{value:,.0f}'

def render(data):
    data = obj(data)
    ctx = obj(data.get('context_window'))
    inp = number(ctx.get('total_input_tokens'))
    out = number(ctx.get('total_output_tokens'))
    pct = number(ctx.get('used_percentage'))
    size = number(ctx.get('context_window_size'))
    usage = obj(ctx.get('current_usage'))
    parts = ['TokenPilot', f'Context input {fmt(inp)}/{fmt(size)}', f'Last output {fmt(out)}']
    if pct is not None:
        filled = min(10, int(pct / 10))
        parts.append(f'[{"#"*filled}{"-"*(10-filled)}] {pct:.0f}% context')
        if pct >= 85: parts.append('HIGH CONTEXT')
    else: parts.append('Context % n/a')
    cache = number(usage.get('cache_read_input_tokens'))
    if cache is not None: parts.append(f'Cache read {fmt(cache)}')
    limits = obj(data.get('rate_limits'))
    for key, label in [('five_hour','5h limit'), ('seven_day','7d limit')]:
        value = number(obj(limits.get(key)).get('used_percentage'))
        if value is not None: parts.append(f'{label} {value:.0f}%')
    return ' | '.join(parts)

if __name__ == '__main__':
    try: print(render(json.load(sys.stdin)))
    except (ValueError, OSError): print('TokenPilot | telemetry unavailable')
