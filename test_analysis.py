Run python -m unittest -v test_analysis
test_insufficient_data (test_analysis.TestAnalysis.test_insufficient_data) ... ok
test_invalid_data (test_analysis.TestAnalysis.test_invalid_data) ... ok
test_valid_data (test_analysis.TestAnalysis.test_valid_data) ... FAIL

======================================================================
FAIL: test_valid_data (test_analysis.TestAnalysis.test_valid_data)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/runner/work/gold-trading-ia/gold-trading-ia/test_analysis.py", line 14, in test_valid_data
    self.assertIn(
AssertionError: 'No clear trend' not found in ['BULLISH', 'BEARISH', 'NEUTRAL']

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
Error: Process completed with exit code 1.
