from ratcar import config as C
from ratcar.logic import to_wheels, safety_filter
from ratcar.sim import ChaseEnv
from gymnasium.utils.env_checker import check_env

def test_no_reverse_and_speed_cap():
    assert to_wheels([-1, 0]) == (0.0, 0.0)
    assert max(to_wheels([1, 1])) <= C.MAX_SPEED

def test_safety_pivots_near_wall():
    (l, r), blocked = safety_filter((0.5, 0.5), 0.05)
    assert blocked and l == -r

def test_env():
    check_env(ChaseEnv(), skip_render_check=True)
