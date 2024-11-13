import torch
from torch.utils.data import DataLoader
from FCModel import FCModel
from MRPCDataset import MRPCDataset
from transformers import BertTokenizer, BertModel
# 设置模型路径
model_path = "/root/model"
# 载入数据预处理模块
mrpcDataset = MRPCDataset()
train_loader = DataLoader(dataset=mrpcDataset, batch_size=16, shuffle=True)
print("数据载入完成")

# 设置运行设备
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print("设备配置完成")

# 加载本地的 bert 模型和 tokenizer
tokenizer = BertTokenizer.from_pretrained(model_path)
bert_model = BertModel.from_pretrained(model_path)
bert_model.to(device)
print("bert层模型创建完成")

# 创建模型对象
model = FCModel()
model = model.to(device)
print("全连接层模型创建完成")

# 定义优化器&损失函数
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
bert_optimizer = torch.optim.Adam(bert_model.parameters(), lr=0.001)
crit = torch.nn.BCELoss()

# 计算准确率的公式
def binary_accuracy(predict, label):
    rounded_predict = torch.round(predict)
    correct = (rounded_predict == label).float()
    accuracy = correct.sum() / len(correct)
    return accuracy

# 定义训练方法
def train():
    # 记录统计信息
    epoch_loss, epoch_acc = 0., 0.
    total_len = 0

    # 分 batch 进行训练
    for i, data in enumerate(train_loader):
        bert_model.train()
        model.train()

        sentence, label = data
        label = label.cuda()

        # 编码输入文本
        encoding = tokenizer(sentence, return_tensors='pt', padding=True, truncation=True)
        # 将输入数据移动到设备（GPU 或 CPU）
        bert_output = bert_model(**encoding.to(device))
        pooler_output = bert_output.pooler_output
        # 通过全连接层进行预测
        predict = model(pooler_output).squeeze()

        loss = crit(predict, label.float())
        acc = binary_accuracy(predict, label)

        # 反向传播
        optimizer.zero_grad()  # 把梯度重置为零
        bert_optimizer.zero_grad()
        loss.backward()  # 求导
        optimizer.step()  # 更新模型
        bert_optimizer.step()

        epoch_loss += loss * len(label)
        epoch_acc += acc * len(label)
        total_len += len(label)

        print("batch %d loss:%f accuracy:%f" % (i, loss, acc))

    return epoch_loss / total_len, epoch_acc / total_len

# 开始训练
Num_Epoch = 3
index = 0
for epoch in range(Num_Epoch):
    epoch_loss, epoch_acc = train()
    index += 1
    print("EPOCH %d loss:%f accuracy:%f" % (index, epoch_loss, epoch_acc))
