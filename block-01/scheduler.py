def pick(jobs, available, remaining):
    if not available:
        return None
    eligible = []
    for idx, j in enumerate(jobs):
        cost = j.get('cost')
        if j.get('state') != 'queued':
            continue
        if not isinstance(cost, int) or cost < 0:
            continue
        if cost > remaining:
            continue
        eligible.append((idx, j))
    if not eligible:
        return None
    # Higher priority wins; tie-breaker: input order (lower index first)
    eligible.sort(key=lambda x: (-x[1]['priority'], x[0]))
    return eligible[0][1]['id']