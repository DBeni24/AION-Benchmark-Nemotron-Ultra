import pytest
from decimal import Decimal
from ledger import summarize, to_csv


class TestSummarize:
    def test_empty_list_returns_empty_dict(self):
        assert summarize([], "2024-01") == {}
    
    def test_basic_summarize(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
            {"id": "2", "timestamp": "2024-01-20", "provider": "B", "net_huf": "2000", "status": "success"},
        ]
        result = summarize(rows, "2024-01", vat=0.27)
        assert result["A"] == Decimal("1270.00")
        assert result["B"] == Decimal("2540.00")
    
    def test_only_success_and_failed_count(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
            {"id": "2", "timestamp": "2024-01-20", "provider": "B", "net_huf": "2000", "status": "failed"},
            {"id": "3", "timestamp": "2024-01-25", "provider": "C", "net_huf": "3000", "status": "cancelled"},
        ]
        result = summarize(rows, "2024-01")
        assert "A" in result
        assert "B" in result
        assert "C" not in result
    
    def test_first_occurrence_of_id_counts(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
            {"id": "1", "timestamp": "2024-01-20", "provider": "B", "net_huf": "5000", "status": "success"},
        ]
        result = summarize(rows, "2024-01")
        assert result["A"] == Decimal("1270.00")
        assert "B" not in result
    
    def test_only_specified_month_counts(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
            {"id": "2", "timestamp": "2024-02-15", "provider": "A", "net_huf": "2000", "status": "success"},
        ]
        result = summarize(rows, "2024-01")
        assert result["A"] == Decimal("1270.00")
    
    def test_rounding_half_up(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000.005", "status": "success"},
        ]
        result = summarize(rows, "2024-01", vat=0.27)
        # 1000.005 * 1.27 = 1270.00635 -> rounded to 1270.01
        assert result["A"] == Decimal("1270.01")
    
    def test_negative_vat_raises(self):
        with pytest.raises(ValueError, match="vat must not be negative"):
            summarize([], "2024-01", vat=-0.1)
    
    def test_invalid_month_format_raises(self):
        with pytest.raises(ValueError, match="invalid month format"):
            summarize([], "2024/01")
        with pytest.raises(ValueError, match="invalid month format"):
            summarize([], "01-2024")
        with pytest.raises(ValueError, match="invalid month format"):
            summarize([], "2024-13")
    
    def test_missing_keys_raises(self):
        rows = [{"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000"}]
        with pytest.raises(ValueError, match="missing required keys"):
            summarize(rows, "2024-01")
    
    def test_invalid_timestamp_raises(self):
        rows = [{"id": "1", "timestamp": "invalid", "provider": "A", "net_huf": "1000", "status": "success"}]
        with pytest.raises(ValueError, match="invalid timestamp"):
            summarize(rows, "2024-01")
    
    def test_negative_net_huf_raises(self):
        rows = [{"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "-100", "status": "success"}]
        with pytest.raises(ValueError, match="invalid net_huf"):
            summarize(rows, "2024-01")
    
    def test_invalid_net_huf_raises(self):
        rows = [{"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "abc", "status": "success"}]
        with pytest.raises(ValueError, match="invalid net_huf"):
            summarize(rows, "2024-01")
    
    def test_non_dict_row_raises(self):
        rows = ["not a dict"]
        with pytest.raises(ValueError, match="row must be a dict"):
            summarize(rows, "2024-01")
    
    def test_multiple_rows_same_provider(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
            {"id": "2", "timestamp": "2024-01-20", "provider": "A", "net_huf": "2000", "status": "success"},
        ]
        result = summarize(rows, "2024-01")
        # Total net = 3000, gross = 3000 * 1.27 = 3810.00
        assert result["A"] == Decimal("3810.00")
    
    def test_vat_zero(self):
        rows = [
            {"id": "1", "timestamp": "2024-01-15", "provider": "A", "net_huf": "1000", "status": "success"},
        ]
        result = summarize(rows, "2024-01", vat=0)
        assert result["A"] == Decimal("1000.00")


class TestToCSV:
    def test_basic_csv(self):
        summary = {"A": Decimal("1270.00"), "B": Decimal("2540.00")}
        csv_output = to_csv(summary)
        lines = csv_output.strip().split('\n')
        assert lines[0] == 'provider,gross_huf'
        assert lines[1] == 'A,1270.00'
        assert lines[2] == 'B,2540.00'
    
    def test_csv_sorted_by_provider(self):
        summary = {"Z": Decimal("100.00"), "A": Decimal("200.00")}
        csv_output = to_csv(summary)
        lines = csv_output.strip().split('\n')
        assert lines[1] == 'A,200.00'
        assert lines[2] == 'Z,100.00'
    
    def test_empty_summary(self):
        summary = {}
        csv_output = to_csv(summary)
        lines = csv_output.strip().split('\n')
        assert lines[0] == 'provider,gross_huf'
        assert len(lines) == 1
    
    def test_csv_lf_ending(self):
        summary = {"A": Decimal("100.00")}
        csv_output = to_csv(summary)
        assert csv_output.endswith('\n')
        assert '\r\n' not in csv_output
    
    def test_csv_quoting(self):
        summary = {"Provider,Inc": Decimal("100.00")}
        csv_output = to_csv(summary)
        assert '"Provider,Inc"' in csv_output
    
    def test_invalid_summary_raises(self):
        with pytest.raises(ValueError, match="summary must be a dict"):
            to_csv("not a dict")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])