from app.archive import WINDOW_SECONDS, RecentWindow


def test_window_averages_three_samples_after_each_rotation():
    times = iter(
        [
            0,
            0,
            1,
            2,
            WINDOW_SECONDS,
            WINDOW_SECONDS + 1,
            WINDOW_SECONDS + 2,
            2 * WINDOW_SECONDS,
            2 * WINDOW_SECONDS + 1,
            2 * WINDOW_SECONDS + 2,
        ]
    )
    window = RecentWindow(clock=lambda: next(times))

    assert [window.observe(n) for n in (2, 4, 6)] == [None, None, 4]
    assert [window.observe(n) for n in (1, 2, 6)] == [None, None, 3]
    assert [window.observe(n) for n in (0, 0, 0)] == [None, None, 0]
