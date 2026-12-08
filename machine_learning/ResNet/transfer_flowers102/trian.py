import os
import torch
import time
import torch.nn as nn
import torch.optim as optim
from torchvision import transforms, models
from torch.utils.data import Dataset, DataLoader
from PIL import Image

log_path = r"./train_log.txt"
device = torch.device("mps")

class Flowers102Dataset(Dataset):
    def __init__(self, root_dir, list_file, transform = None):
        self.root_dir = root_dir
        self.transform = transform
        self.image_paths = []
        self.labels = []

        with open(os.path.join(root_dir, list_file), "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                parts = line.split()
                if len(parts) >= 2:
                    img_name = parts[0]
                    label = int(parts[1])

                    # 拼接完整图片路径
                    img_path = os.path.join(root_dir, img_name)
                    self.image_paths.append(img_path)
                    self.labels.append(label)

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img_path = self.image_paths[idx]
        label = self.labels[idx]
        img = Image.open(img_path).convert("RGB")
        if self.transform:
            img = self.transform(img)
        return img, label


def main():
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"训练开始时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    train_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.RandomCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness = 0.2, contrast = 0.2),
        transforms.ToTensor(),
        transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
    ])

    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
    ])


    data_root = r"/Users/j/Desktop/python_study/machine_learning/ResNet/transfer_flowers102/flowers102"

    train_dataset = Flowers102Dataset(root_dir = data_root, list_file = "train_list.txt", transform = train_transform)
    val_dataset = Flowers102Dataset(root_dir = data_root, list_file = "val_list.txt", transform = val_transform)

    train_loader = DataLoader(train_dataset, batch_size = 32, shuffle = True)
    val_loader = DataLoader(val_dataset, batch_size = 32, shuffle = False)

    model = models.resnet34(weights = models.ResNet34_Weights.IMAGENET1K_V1)
    for param in model.parameters():
        param.requires_grad = False

    num_features = model.fc.in_features
    model.fc = nn.Linear(num_features, 102)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.fc.parameters(), lr = 0.001)

    best_acc = 0.0
    epochs = 10

    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for img, label in train_loader:
            img, label = img.to(device), label.to(device)
            optimizer.zero_grad()
            outputs = model(img)
            loss = criterion(outputs, label)
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        # 验证阶段
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for img, label in val_loader:
                img, label = img.to(device), label.to(device)
                outputs = model(img)
                _, predicted = torch.max(outputs, dim=1)
                total += label.size(0)
                correct += (predicted == label).sum().item()

        acc = correct / total
        log_text = f"Epoch [{epoch + 1}/{epochs}] | Loss: {total_loss / len(train_loader):.4f} | Val Acc: {acc:.4f}\n"
        print(log_text.strip())
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_text)

        if acc > best_acc:
            best_acc = acc
            save_dict = {
                "epoch": epoch + 1,
                "best_acc": best_acc,
                "model_state_dict": model.state_dict()
            }
            torch.save(save_dict, r"./best.pth")

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"训练结束时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n最佳验证准确率：{best_acc:.4f}\n")

if __name__ == '__main__':
    main()