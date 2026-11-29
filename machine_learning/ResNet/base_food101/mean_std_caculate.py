import torch
from torchvision import transforms
from torch.utils.data import DataLoader
from PIL import Image
import os
import json

class MeanStdDataset(torch.utils.data.Dataset):
    def __init__(self, root_dir, json_file):
        self.root_dir = root_dir
        self.image_paths = []
        with open(json_file, "r", encoding = "utf-8") as f:
            data = json.load(f)
        for item in data.get("images", []):
            file_name = item["file_name"]
            img_path = os.path.join(root_dir, "images", file_name)
            self.image_paths.append(img_path)

        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img = Image.open(self.image_paths[idx]).convert("RGB")
        return self.transform(img)


dataset = MeanStdDataset(
    root_dir="/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/test",
    json_file="/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/test/test.json"
)
loader = DataLoader(dataset, batch_size = 64, shuffle = False)

cnt = 0
fst_moment = torch.zeros(3)
snd_moment = torch.zeros(3)

for images in loader:
    b_size = images.size(0)
    nb_pixels = b_size * images.size(2) * images.size(3)

    images = images.view(b_size, 3, -1)
    fst_moment += images.sum(dim  =[0, 2])
    snd_moment += (images ** 2).sum(dim = [0, 2])
    cnt += nb_pixels

mean = fst_moment / cnt
std = torch.sqrt(snd_moment / cnt - mean ** 2)

print(f"数据集一共有{len(dataset)}张图片。")
print(f"均值:[{mean[0]:.4f}, {mean[1]:.4f}, {mean[2]:.4f}]")
print(f"标准差:[{std[0]:.4f}, {std[1]:.4f}, {std[2]:.4f}]")
