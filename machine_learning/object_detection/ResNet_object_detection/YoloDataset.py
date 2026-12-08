import torch
from torch.utils.data import Dataset
from PIL import Image
import os

img_dir = "/Users/j/Documents/object detection annotated dataset/YOLODataset/images/tarin"
label_dir = "/Users/j/Documents/object detection annotated dataset/YOLODataset/labels/train"

class YoloDataset(Dataset):
    def __init__(self, img_dir, label_dir, transform = None):
        self.img_dir = img_dir
        self.label_dir = label_dir
        self.transform = transform
        self.img_names = os.listdir(img_dir)

    def __len__(self):
        return len(self.img_names)

    def __getitem__(self, idx):
        img_name = self.img_names[idx]
        img_path = os.path.join(self.img_dir, img_name)
        image = Image.open(img_path).convert("RGB")

        label_name = img_name.replace('.jpg', '.txt')
        label_path = os.path.join(self.label_dir, label_name)

        boxes = []
        labels = []
        if os.path.exists(label_path):
            with open(label_path, 'r') as f:
                for line in f.readlines():
                    data = line.strip().split()
                    labels.append(int(data[0]))
                    boxes.append([float(data[1]), float(data[2]), float(data[3]), float(data[4])])

        image = self.transform(image) if self.transform else image
        target = {
            "boxes": torch.tensor(boxes, dtype = torch.float32),
            "labels": torch.tensor(labels, dtype = torch.int64)
        }
        return image, target