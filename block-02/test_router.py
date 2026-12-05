import pytest
from router import route


class TestRoute:
    def test_empty_providers_returns_none(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        assert route(task, []) is None

    def test_disabled_provider_excluded(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'A', 'local': False, 'vision': True, 'enabled': False, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'B', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'B'

    def test_private_task_excludes_local(self):
        task = {'private': True, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'local', 'local': True, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'cloud', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'cloud'

    def test_vision_task_excludes_non_vision(self):
        task = {'private': False, 'vision': True, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'no_vision', 'local': False, 'vision': False, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'has_vision', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'has_vision'

    def test_cost_exceeds_max_cost_excluded(self):
        task = {'private': False, 'vision': False, 'max_cost': 10, 'min_quality': 0}
        providers = [
            {'name': 'cheap', 'local': False, 'vision': True, 'enabled': True, 'cost': 5, 'quality': 80, 'free_left': 5},
            {'name': 'expensive', 'local': False, 'vision': True, 'enabled': True, 'cost': 15, 'quality': 90, 'free_left': 5},
        ]
        assert route(task, providers) == 'cheap'

    def test_quality_below_min_quality_excluded(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 85}
        providers = [
            {'name': 'low_q', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'high_q', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 90, 'free_left': 5},
        ]
        assert route(task, providers) == 'high_q'

    def test_non_local_free_left_zero_excluded(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'no_free', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 0},
            {'name': 'has_free', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'has_free'

    def test_local_provider_free_left_ignored(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'local', 'local': True, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 0},
        ]
        assert route(task, providers) == 'local'

    def test_smallest_cost_wins(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'expensive', 'local': False, 'vision': True, 'enabled': True, 'cost': 20, 'quality': 90, 'free_left': 5},
            {'name': 'cheap', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'cheap'

    def test_equal_cost_higher_quality_wins(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'lower_q', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'higher_q', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 90, 'free_left': 5},
        ]
        assert route(task, providers) == 'higher_q'

    def test_equal_cost_quality_name_order(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'zebra', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
            {'name': 'apple', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'apple'

    def test_no_eligible_returns_none(self):
        task = {'private': True, 'vision': True, 'max_cost': 5, 'min_quality': 90}
        providers = [
            {'name': 'A', 'local': True, 'vision': False, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) is None

    def test_does_not_modify_input(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [{'name': 'A', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5}]
        original = [dict(p) for p in providers]
        route(task, providers)
        assert providers == original

    def test_missing_keys_handled(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [{'name': 'A', 'enabled': True}]
        assert route(task, providers) == 'A'

    def test_cost_none_handled(self):
        task = {'private': False, 'vision': False, 'max_cost': 100, 'min_quality': 0}
        providers = [
            {'name': 'no_cost', 'local': False, 'vision': True, 'enabled': True, 'quality': 80, 'free_left': 5},
            {'name': 'has_cost', 'local': False, 'vision': True, 'enabled': True, 'cost': 10, 'quality': 80, 'free_left': 5},
        ]
        assert route(task, providers) == 'no_cost'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])