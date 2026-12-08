import os
import torch
import time
import torch.nn as nn
import torch.optim as optim
from torchvision import transforms
from torch.utils.data import DataLoader
from model import ResNetDetector
from YoloDataset import YoloDataset


log_path = r"/Users/j/Desktop/python_study/machine_learning/object_detection/ResNet_object_detection/train_log.txt"
os.makedirs(os.path.dirname(log_path), exist_ok = True)

old_weight_path = r"/Users/j/Desktop/python_study/Cat_Dog_Classification/cat_dog_cnn.pth"
save_weight_path = r"/Users/j/Desktop/python_study/machine_learning/object_detection/ResNet_object_detection/best_detector.pth"
device = torch.device("mps")

def custom_loss(predictions, targets):
    loss_box = nn.MSELoss()(predictions[:, :, 0:4], targets[:, :, 0:4])
    loss_conf = nn.BCEWithLogitsLoss()(predictions[:, :, 4], targets[:, :, 4])
    return loss_box + loss_conf

def main():
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"训练开始时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.ColorJitter(brightness = 0.2, contrast = 0.2),
        transforms.ToTensor(),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
    ])

    train_img_dir = "/Users/j/Documents/object detection annotated dataset/cat/YOLODataset/images/train"
    train_label_dir = "/Users/j/Documents/object detection annotated dataset/cat/YOLODataset/labels/train"
    val_img_dir = "/Users/j/Documents/object detection annotated dataset/cat/YOLODataset/images/val"
    val_label_dir = "/Users/j/Documents/object detection annotated dataset/cat/YOLODataset/labels/val"

    train_dataset = YoloDataset(train_img_dir, train_label_dir, transform = train_transform)
    val_dataset = YoloDataset(val_img_dir, val_label_dir, transform = val_transform)

    train_loader = DataLoader(train_dataset, batch_size = 36, shuffle = True)
    val_loader = DataLoader(val_dataset, batch_size = 36, shuffle = False)

    model = ResNetDetector(num_boxes = 5, num_classes = 1).to(device)

    if os.path.exists(old_weight_path):
        checkpoint = torch.load(old_weight_path, map_location = device)

        if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
            old_weights = checkpoint["model_state_dict"]
        else:
            old_weights = checkpoint

        new_weights = model.state_dict()
        pretrained_dict = {k: v for k, v in old_weights.items()
                           if k in new_weights and v.shape == new_weights[k].shape}

        new_weights.update(pretrained_dict)
        model.load_state_dict(new_weights)

    optimizer = optim.Adam(model.parameters(), lr = 0.001)
    epochs = 50

    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for img, target in train_loader:
            img, target = img.to(device), target.to(device)
            optimizer.zero_grad()

            outputs = model(img)
            loss = custom_loss(outputs, target)

            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        # 验证阶段
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for img, target in val_loader:
                img, target = img.to(device), target.to(device)
                outputs = model(img)
                val_loss += custom_loss(outputs, target).item()

        avg_train_loss = total_loss / len(train_loader)
        avg_val_loss = val_loss / len(val_loader)

        log_text = f"Epoch [{epoch + 1}/{epochs}] | Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}\n"
        print(log_text.strip())
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_text)

        # 保存模型
        save_dict = {
            "epoch": epoch + 1,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict()
        }
        torch.save(save_dict, save_weight_path)

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"训练结束时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

if __name__ == '__main__':
    main()