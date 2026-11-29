import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

data_dir = r"/Users/j/Desktop/python_study/Cat_Dog_Classification/PetImages"

calc_transform = transforms.Compose([
    transforms.Resize((64,64)),
    transforms.ToTensor()
])

dataset = datasets.ImageFolder(data_dir, transform = calc_transform)
dataloader = DataLoader(dataset, batch_size = 100, shuffle = False)

mean = torch.zeros(3)
snd_moment = torch.zeros(3)
total_pixels = 0

for images, labels in dataloader:
    b_size = images.size(0)
    images = images.view(b_size, 3, -1)
    mean += images.sum(dim = [0, 2])
    snd_moment += (images ** 2).sum(dim = [0, 2])
    total_pixels += b_size * images.size(-1)

mean = mean / total_pixels
std = torch.sqrt(snd_moment / total_pixels - mean ** 2)

print(f"均值: {mean.tolist()}")
print(f"标准差: {std.tolist()}")
