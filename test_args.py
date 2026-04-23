import sys
import os

# Create a dummy CSV so the code doesn't exit early
with open("dummy_test.csv", "w", encoding="utf-8") as f:
    f.write("sender,rcpt,subject,content,@timestamp\n")
    f.write("test@test.com,test,test subject,test content,2024-01-01T00:00:00\n")

# mock argv
sys.argv = ['csv_pipeline.py', '--no-interactive']
import csv_pipeline

# override config
def mock_wizard():
    print("Mocking wizard: All filters OFF")
    return {
        "input_dir": os.path.abspath("."),
        "columns": csv_pipeline.DEFAULT_COLUMNS[:],
        "trim_length": 0,
        "translate_mode": "跳过翻译",
        "backend": None,
        "use_cluster": False,
        "use_long_sender": False,
        "use_rules": False,
        "do_split": False,
    }
csv_pipeline.run_wizard = mock_wizard

print("Running pipeline...")
csv_pipeline.main()

os.remove("dummy_test.csv")
