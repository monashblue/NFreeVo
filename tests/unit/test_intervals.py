from qdapp.core.intervals import merge_intervals, subtract_interval, interval_coverage

def test_merge_touching_and_overlap():
    assert merge_intervals([(0,2),(2,4),(8,9),(3,7)]) == [(0,7),(8,9)]

def test_subtract_middle():
    assert subtract_interval([(0,10)],3,7) == [(0,3),(7,10)]

def test_coverage_counts_union():
    assert interval_coverage([(0,5),(3,8)],10) == 80
