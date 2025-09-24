import torch

CPU = "cpu"
CUDA = "cuda" if torch.cuda.is_available() else "cpu"
