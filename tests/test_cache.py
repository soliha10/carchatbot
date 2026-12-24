from app.cache import ttl_cache


def test_cache_hits_and_expires():
    calls = []

    @ttl_cache(seconds=60)
    def slow(x):
        calls.append(x)
        return x * 2

    assert slow(2) == 4 and slow(2) == 4 and calls == [2]
    assert slow(3) == 6 and calls == [2, 3]

    @ttl_cache(seconds=0)
    def fresh(x):
        calls.append(x)
        return x

    fresh(1), fresh(1)
    assert calls.count(1) == 2
