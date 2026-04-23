#!/usr/bin/env python3
import csv

with open('test_azure_translate_sample_azure_translated.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(f"Subject: {row['subject']} -> {row['subject_zh']}")
