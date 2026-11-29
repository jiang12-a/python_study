import os
import json
import torch
import time
import torch.nn as nn
import torch.optim as optim
import torchvision.models as models
from torchvision import transforms
from torch.utils.data import Dataset, DataLoader
from PIL import Image

device = torch.device("mps")

log_path = r"/machine_learning/ResNet/transfer_food101/train_log.txt"
save_path = r"/machine_learning/ResNet/transfer_food101/best.pth"


class Food101Dataset(Dataset):
    def __init__(self, root_dir, json_file, transform = None):
        self.root_dir = root_dir
        self.transform = transform
        self.image_paths = []
        self.labels = []
        self.class_to_idx = {}
        new_labels = []

        with open(json_file, "r", encoding = "utf-8") as f:
            data = json.load(f)

        for item in data.get("images", []):
            file_name = item["file_name"]
            cls_name = file_name.rsplit('_', 1)[0]
            img_path = os.path.join(root_dir, "images", file_name)
            self.image_paths.append(img_path)
            self.labels.append(cls_name)

        unique_classes = sorted(list(set(self.labels)))
        for i, cls_name in enumerate(unique_classes):
            self.class_to_idx[cls_name] = i
        self.classes = unique_classes

        for cls_name in self.labels:
            new_labels.append(self.class_to_idx[cls_name])
        self.labels = new_labels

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
    with open(log_path, "w", encoding = "utf-8") as f:
        f.write(f"训练开始时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    train_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.RandomCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness = 0.2, contrast = 0.2),
        transforms.ToTensor(),
        transforms.Normalize((0.5593, 0.4436, 0.3269), (0.2580, 0.2629, 0.2657))
    ])

    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize((0.5593, 0.4436, 0.3269), (0.2580, 0.2629, 0.2657))
    ])

    train_root = "/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/test"
    train_json = "/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/test/test.json"
    val_root = "/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/val"
    val_json = "/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/val/val.json"

    train_dataset = Food101Dataset(root_dir = train_root, json_file = train_json, transform = train_transform)
    val_dataset = Food101Dataset(root_dir = val_root, json_file = val_json, transform = val_transform)

    train_loader = DataLoader(train_dataset, batch_size = 32, shuffle = True)
    val_loader = DataLoader(val_dataset, batch_size = 32, shuffle = False)

    model = models.resnet50(weights = models.ResNet50_Weights.DEFAULT)

    for param in model.parameters():
        param.requires_grad = False
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, 101)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()

    epochs = 60
    freeze_epochs = 5
    optimizer = optim.Adam(model.fc.parameters(), lr = 1e-3)

    best_acc = 0.0

    for epoch in range(epochs):
        if epoch == freeze_epochs:
            for param in model.parameters():
                param.requires_grad = True
            optimizer = optim.Adam(model.parameters(), lr = 1e-4)
            print("解冻骨干网络，进入全网络微调阶段")
            with open(log_path, "a", encoding = "utf-8") as f:
                f.write("解冻骨干网络，进入全网络微调阶段\n")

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

        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for img, label in val_loader:
                img, label = img.to(device), label.to(device)
                outputs = model(img)
                _, predicted = torch.max(outputs, dim = 1)
                total += label.size(0)
                correct += (predicted == label).sum().item()

        acc = correct / total
        log_text = f"Epoch [{epoch + 1}/{epochs}] | Loss: {total_loss / len(train_loader):.4f} | Val Acc: {acc:.4f}\n"
        print(log_text.strip())
        with open(log_path, "a", encoding = "utf-8") as f:
            f.write(log_text)

        if acc > best_acc:
            best_acc = acc
            save_dict = {
                "epoch": epoch + 1,
                "best_acc": best_acc,
                "model_state_dict": model.state_dict()
            }
            torch.save(save_dict, save_path)

if __name__ == '__main__':
    main()