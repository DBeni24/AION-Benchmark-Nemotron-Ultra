import pytest
from scheduler import pick


class TestPick:
    def test_available_false_returns_none(self):
        jobs = [{'id': '1', 'priority': 10, 'cost': 5, 'state': 'queued'}]
        assert pick(jobs, False, 10) is None

    def test_only_queued_jobs_selected(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 5, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'running'},
            {'id': '3', 'priority': 30, 'cost': 5, 'state': 'done'},
        ]
        assert pick(jobs, True, 10) == '1'

    def test_negative_cost_excluded(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': -5, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '2'

    def test_non_integer_cost_excluded(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 5.5, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '2'

    def test_cost_exceeds_remaining_excluded(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 15, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '2'

    def test_cost_equal_remaining_included(self):
        jobs = [
            {'id': '1', 'priority': 20, 'cost': 10, 'state': 'queued'},
            {'id': '2', 'priority': 10, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '1'  # Higher priority

    def test_higher_priority_wins(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 5, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '2'

    def test_equal_priority_input_order_wins(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 5, 'state': 'queued'},
            {'id': '2', 'priority': 10, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '1'

    def test_no_eligible_returns_none(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 15, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) is None

    def test_empty_jobs_returns_none(self):
        assert pick([], True, 10) is None

    def test_does_not_modify_input(self):
        jobs = [{'id': '1', 'priority': 10, 'cost': 5, 'state': 'queued'}]
        original = [dict(j) for j in jobs]
        pick(jobs, True, 10)
        assert jobs == original

    def test_missing_cost_key_excluded(self):
        jobs = [
            {'id': '1', 'priority': 10, 'state': 'queued'},
            {'id': '2', 'priority': 20, 'cost': 5, 'state': 'queued'},
        ]
        assert pick(jobs, True, 10) == '2'

    def test_cost_zero_allowed(self):
        jobs = [
            {'id': '1', 'priority': 10, 'cost': 0, 'state': 'queued'},
        ]
        assert pick(jobs, True, 0) == '1'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])