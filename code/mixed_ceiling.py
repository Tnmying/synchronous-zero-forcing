"""Equal-depth tree width intervals and unrestricted ceiling time."""


def width_interval(d, root_width, leaves, height):
    """Inclusive range of internal counts for endpoints at exactly this distance."""
    upper_arity = d + 1
    if not root_width * d**height <= leaves <= root_width * upper_arity**height:
        return None
    low = high = 0
    lower_front = upper_front = root_width
    lower_back, upper_back = d**height, upper_arity**height
    for _ in range(height):
        low += max(lower_front, (leaves + upper_back - 1) // upper_back)
        high += min(upper_front, leaves // lower_back)
        lower_front *= d
        upper_front *= upper_arity
        lower_back //= d
        upper_back //= upper_arity
    return low, high


def mixed_tree_levels(d, leaves, internal, deadline):
    """Shortest ceiling tree, compactly specified by its root-to-leaf widths."""
    if d < 2:
        raise ValueError("requires minimum arity at least two")
    for height in range(1, min(deadline, leaves.bit_length()) + 1):
        if d**height > leaves:
            break
        bounds = width_interval(d, 1, leaves, height)
        if bounds is None or not bounds[0] <= internal <= bounds[1]:
            continue
        levels = [1]
        left = internal - 1
        for distance in range(height - 1, 0, -1):
            capacity = (d + 1)**distance
            low = max(d * levels[-1], (leaves + capacity - 1) // capacity)
            high = min((d + 1) * levels[-1], leaves // d**distance)
            while low < high:
                middle = (low + high + 1) // 2
                if width_interval(d, middle, leaves, distance)[0] <= left:
                    low = middle
                else:
                    high = middle - 1
            levels.append(low)
            left -= low
        return tuple(levels + [leaves])
    return None


def unrestricted_ceiling_time(d, internal, high_count):
    """Minimum rounds on connected graphs for a prescribed balanced product."""
    if d < 2 or internal < 1 or not 0 <= high_count <= internal:
        raise ValueError("invalid target counts")
    slots = rounds = 0
    while slots < internal:
        slots = 1 + d * slots + min(high_count, slots)
        rounds += 1
    return rounds
