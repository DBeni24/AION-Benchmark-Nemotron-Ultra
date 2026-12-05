def route(task, providers):
    private = task.get('private', False)
    vision = task.get('vision', False)
    max_cost = task.get('max_cost')
    min_quality = task.get('min_quality')

    eligible = []
    for p in providers:
        if not p.get('enabled', True):
            continue
        if private and p.get('local', False):
            continue
        if vision and not p.get('vision', False):
            continue
        cost = p.get('cost', 0)
        if max_cost is not None and cost > max_cost:
            continue
        quality = p.get('quality', 0)
        if min_quality is not None and quality < min_quality:
            continue
        if not p.get('local', False):
            free_left = p.get('free_left', float('inf'))
            if free_left <= 0:
                continue
        eligible.append(p)

    if not eligible:
        return None

    eligible.sort(key=lambda p: (p.get('cost', 0), -p.get('quality', 0), p.get('name', '')))
    return eligible[0]['name']