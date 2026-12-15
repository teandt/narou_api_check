"""
Tests for narou_main module
"""

import os
import sys
from argparse import ArgumentTypeError
from unittest.mock import patch

import pytest

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import narou_main


class TestYear4Type:
    """Tests for year4_type validation function"""

    def test_year4_type_valid_year(self):
        """Test valid 4-digit year"""
        result = narou_main.year4_type("2024")
        assert result == 2024
        assert isinstance(result, int)

    def test_year4_type_valid_year_range(self):
        """Test various valid years"""
        assert narou_main.year4_type("2000") == 2000
        assert narou_main.year4_type("1999") == 1999
        assert narou_main.year4_type("2099") == 2099

    @pytest.mark.parametrize("invalid_year", ["202", "20249", "202a", ""])
    def test_year4_type_invalid_year(self, invalid_year):
        """Test that invalid year values raise error"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type(invalid_year)

    def test_year4_type_non_year(self):
        """Test that Python datetime's upper valid year is accepted"""
        assert narou_main.year4_type("9999") == 9999


class TestMainArgumentParsing:
    """Tests for command-line argument parsing"""

    def test_lm_option_parsing(self):
        """Test -lm option parsing"""
        args = narou_main.build_parser().parse_args(["-lm", "2020", "2024", "100"])

        assert args.lm == ["2020", "2024", "100"]

    def test_lh_option_parsing(self):
        """Test -lh option parsing"""
        args = narou_main.build_parser().parse_args(["-lh", "2024", "100"])

        assert args.lh == ["2024", "100"]

    def test_nt_option_parsing(self):
        """Test -nt option parsing"""
        args = narou_main.build_parser().parse_args(["-nt", "2020", "2024"])

        assert args.nt == [2020, 2024]

    def test_no_option_provided(self):
        """Test when no option is provided"""
        args = narou_main.build_parser().parse_args([])

        assert args.lm is None
        assert args.lh is None
        assert args.nt is None


class TestLmOptionValidation:
    """Tests for -lm option input validation"""

    def test_lm_valid_inputs(self):
        """Test valid -lm inputs"""
        args = narou_main.build_parser().parse_args(["-lm", "2020", "2024", "100"])

        assert narou_main.year4_type(args.lm[0]) == 2020
        assert narou_main.year4_type(args.lm[1]) == 2024
        assert narou_main.parse_limit_count(args.lm[2]) == 100

    def test_lm_invalid_start_year(self):
        """Test -lm with invalid start year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("202")

    def test_lm_invalid_end_year(self):
        """Test -lm with invalid end year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("202a")

    def test_lm_limit_count_zero(self):
        """Test -lm with LIMIT_COUNT = 0"""
        with pytest.raises(ValueError):
            narou_main.parse_limit_count("0")

    def test_lm_limit_count_negative(self):
        """Test -lm with negative LIMIT_COUNT"""
        with pytest.raises(ValueError):
            narou_main.parse_limit_count("-1")

    def test_lm_limit_count_non_numeric(self):
        """Test -lm with non-numeric LIMIT_COUNT"""
        with pytest.raises(ValueError):
            narou_main.parse_limit_count("abc")


class TestLhOptionValidation:
    """Tests for -lh option input validation"""

    def test_lh_valid_inputs(self):
        """Test valid -lh inputs"""
        args = narou_main.build_parser().parse_args(["-lh", "2024", "100"])

        assert narou_main.year4_type(args.lh[0]) == 2024
        assert narou_main.parse_limit_count(args.lh[1]) == 100

    def test_lh_invalid_year(self):
        """Test -lh with invalid year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("202")

    def test_lh_limit_count_zero(self):
        """Test -lh with LIMIT_COUNT = 0"""
        with pytest.raises(ValueError):
            narou_main.parse_limit_count("0")

    def test_lh_limit_count_non_numeric(self):
        """Test -lh with non-numeric LIMIT_COUNT"""
        with pytest.raises(ValueError):
            narou_main.parse_limit_count("xyz")


class TestNtOptionValidation:
    """Tests for -nt option input validation"""

    def test_nt_valid_inputs(self):
        """Test valid -nt inputs"""
        args = narou_main.build_parser().parse_args(["-nt", "2015", "2024"])

        assert args.nt == [2015, 2024]

    def test_nt_invalid_start_year(self):
        """Test -nt with invalid start year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("201")

    def test_nt_invalid_end_year(self):
        """Test -nt with invalid end year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("202a")

    def test_nt_reversed_years(self):
        """Test -nt with start_year > end_year"""
        # This depends on implementation - the script may allow this
        start_year = narou_main.year4_type("2024")
        end_year = narou_main.year4_type("2015")

        # No error raised by year4_type itself
        assert start_year == 2024
        assert end_year == 2015


class TestFunctionCalls:
    """Tests for actual function invocations"""

    def test_lm_calls_get_title_length_mean(self):
        """Test that -lm option calls get_title_length_mean"""
        with patch("narou_main.tm.get_title_length_mean") as mock_func:
            narou_main.main(["-lm", "2020", "2024", "100"])

            mock_func.assert_called_once_with(2020, 2024, 100)

    def test_lh_calls_get_title_length_hist(self):
        """Test that -lh option calls get_title_length_hist"""
        with patch("narou_main.tm.get_title_length_hist") as mock_func:
            narou_main.main(["-lh", "2024", "100"])

            mock_func.assert_called_once_with(2024, 100)

    def test_nt_calls_get_nobel_type_nums(self):
        """Test that -nt option calls get_nobel_type_nums"""
        with patch("narou_main.tm.get_nobel_type_nums") as mock_func:
            narou_main.main(["-nt", "2015", "2024"])

            mock_func.assert_called_once_with(2015, 2024)


class TestErrorHandling:
    """Tests for error handling in main script"""

    def test_argument_error_handling(self, capsys):
        """Test proper error message for invalid arguments"""
        with patch("narou_main.tm.get_title_length_mean") as plot:
            with pytest.raises(SystemExit) as exc_info:
                narou_main.main(["-lm", "2024", "2024", "0"])

        assert exc_info.value.code == 2
        assert "LIMIT_COUNT には1以上の整数を指定してください" in capsys.readouterr().err
        plot.assert_not_called()

    def test_type_error_on_invalid_year(self):
        """Test type error handling for invalid year"""
        with pytest.raises(ArgumentTypeError):
            narou_main.year4_type("not_a_year")
