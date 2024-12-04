import torch
from torch.utils.data import DataLoader
from FCModel import FCModel  # 该项目中自己写的全连接层
from MRPCDataset import MRPCDataset  # 该项目中自己写的 Dataset
from transformers import BertTokenizer, BertModel  # Huggingface 预训练 BERT 所需要的组件

# 载入数据预处理模块
mrpcDataset = MRPCDataset()
train_loader = DataLoader(dataset=mrpcDataset, batch_size=16, shuffle=True)
print("数据载入完成")

# 设置运行设备
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"设备配置完成: {device}")

# 加载 BERT 模型
tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
bert_model = BertModel.from_pretrained("bert-base-uncased")
bert_model.to(device)
print("BERT 模型创建完成")

# 创建全连接层模型对象
model = FCModel()
model = model.to(device)
print("全连接层模型创建完成")

# 定义优化器和损失函数
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
bert_optimizer = torch.optim.Adam(bert_model.parameters(), lr=0.001)
crit = torch.nn.BCELoss()

# 定义计算准确率的公式
def binary_accuracy(predict, label):
    rounded_predict = torch.round(predict)  # 将概率四舍五入到最近的整数 (0 或 1)
    correct = (rounded_predict == label).float()  # 比较预测和标签
    accuracy = correct.sum() / len(correct)  # 计算准确率
    return accuracy

# 定义训练方法
def train():
    epoch_loss, epoch_acc = 0.0, 0.0  # 初始化统计变量
    total_len = 0  # 总样本数
    # 分 batch 进行训练
    for i, data in enumerate(train_loader):
        print("torch.cuda.memory_allocated():", torch.cuda.memory_allocated())  # 打印 CUDA 内存分配情况

        bert_model.train()
        model.train()

        sentence, label = data
        label = label.to(device)  # 将标签移动到 GPU
        encoding = tokenizer(sentence, return_tensors='pt', padding=True, truncation=True).to(device)  # 编码文本
        bert_output = bert_model(**encoding)  # 获取 BERT 输出
        pooler_output = bert_output.pooler_output  # 获取池化后的输出
        predict = model(pooler_output).squeeze()  # 全连接层预测
        loss = crit(predict, label.float())  # 计算损失
        acc = binary_accuracy(predict, label)  # 计算准确率

        # 梯度下降
        optimizer.zero_grad()  # 重置模型的梯度
        bert_optimizer.zero_grad()  # 重置 BERT 的梯度
        loss.backward()  # 反向传播
        optimizer.step()  # 更新模型参数
        bert_optimizer.step()  # 更新 BERT 参数

        # 累加 loss 和 acc
        epoch_loss += loss.item() * len(label)
        epoch_acc += acc.item() * len(label)
        total_len += len(label)
        print(f"Batch {i} - Loss: {loss:.4f}, Accuracy: {acc:.4f}")

    # 返回平均损失和准确率
    return epoch_loss / total_len, epoch_acc / total_len

# 开始训练
Num_Epoch= 3
index = 0
for epoch in range(Num_Epoch):
    epoch_loss,epoch_acc=train()
    index += 1
    print("EPOCH %d loss:%f accuracy:%f" %(index,epoch_loss,epoch_acc))
