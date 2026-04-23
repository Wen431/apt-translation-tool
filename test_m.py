from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
m = AutoModelForSeq2SeqLM.from_pretrained('facebook/nllb-200-distilled-600M')
t = AutoTokenizer.from_pretrained('facebook/nllb-200-distilled-600M')
print('模型加载成功')