from hello_py.speed_server import check_speed


def test_accepts_inside_range():
    assert check_speed(0.5)[0]


def test_accepts_limits():
    assert check_speed(0.0)[0]
    assert check_speed(1.0)[0]


def test_rejects_outside_range():
    assert not check_speed(1.5)[0]
    assert not check_speed(-0.1)[0]
