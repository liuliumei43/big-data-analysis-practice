from transformers import BertTokenizer, BertForSequenceClassification
import torch

model_name = "uer/roberta-base-finetuned-jd-binary-chinese" # 加载预训练的 tokenizer 和 微调好的情感分类模型(bert-base-chinese)
tokenizer = BertTokenizer.from_pretrained(model_name)
model = BertForSequenceClassification.from_pretrained(model_name)

# 移动模型到 GPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# 准备输入的文本 (中文情感分析)
def predict_sentiment(text):
    # 编码输入
    inputs = tokenizer(text, return_tensors='pt', padding=True, truncation=True,
    max_length=512)
    # 将输入移动到 GPU
    inputs = {key: value.to(device) for key, value in inputs.items()}
    # 模型推理 (不计算梯度)
    with torch.no_grad():
        outputs = model(**inputs)
    # 获取模型的输出 logits 并将其转换为概率
    logits = outputs.logits
    probs = torch.softmax(logits, dim=-1)
    # 获取最大概率的类别 (0: 消极，1: 积极)
    sentiment = torch.argmax(probs, dim=-1).item()
    # 返回情感类别和相应的概率
    return "积极" if sentiment == 1 else "消极", probs

# 测试文本
text = "今天的天气真好，我感到非常开心！"
# text = input("请输入测试文本：")

# 预测情感
sentiment, probability = predict_sentiment(text)
print(f"文本: {text}")
print(f"预测的情感: {sentiment}")
print(f"概率: {probability}")