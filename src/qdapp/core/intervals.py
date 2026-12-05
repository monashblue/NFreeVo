from collections.abc import Iterable

def merge_intervals(intervals: Iterable[tuple[int, int]]) -> list[tuple[int, int]]:
    ordered = sorted((int(a), int(b)) for a, b in intervals if b > a)
    merged: list[list[int]] = []
    for start, end in ordered:
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [(a, b) for a, b in merged]

def subtract_interval(intervals: Iterable[tuple[int, int]],
                      cut_start: int, cut_end: int) -> list[tuple[int, int]]:
    if cut_end <= cut_start:
        return list(intervals)
    result = []
    for start, end in intervals:
        if end <= cut_start or start >= cut_end:
            result.append((start, end))
        else:
            if start < cut_start:
                result.append((start, cut_start))
            if end > cut_end:
                result.append((cut_end, end))
    return result

def interval_coverage(intervals: Iterable[tuple[int, int]], text_length: int) -> float:
    if text_length <= 0:
        return 0.0
    return sum(b-a for a,b in merge_intervals(intervals)) / text_length * 100.0
