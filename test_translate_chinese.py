#!/usr/bin/env python3
from super_fast_dict_service import fast_translate, translate_batch_fast

test_texts = ['Hello World', 'Test message', 'This is a book', 'Performance test']
for text in test_texts:
    result = fast_translate(text)
    print(f'{text} -> {result}')

print('\n批量测试:')
batch_texts = ['Hello', 'World', 'English test', 'Unknown word xyz']
results = translate_batch_fast(batch_texts)
for orig, trans in zip(batch_texts, results):
    print(f'{orig} -> {trans}')