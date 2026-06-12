import torch
import numpy as np
from torchreid.utils import FeatureExtractor

class ReIDExtractor:
    def __init__(self, model_name='osnet_x1_0', device=None):
        if device is None:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        else:
            self.device = device
            
        self.extractor = FeatureExtractor(
            model_name=model_name,
            model_path='', # It will automatically download pretrained weights
            device=self.device
        )
        
    def extract(self, images):
        """
        Extract embeddings from a list of numpy image crops (RGB).
        """
        if not images:
            return []
        
        # Extractor expects a list of images or a batch tensor
        # images is a list of HWC numpy arrays (RGB)
        features = self.extractor(images)
        # Returns a tensor of shape (N, D), convert to numpy
        return features.cpu().numpy()

def compute_cosine_similarity(v1: np.ndarray, v2: np.ndarray) -> float:
    dot_product = np.dot(v1, v2)
    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)
    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0
    return dot_product / (norm_v1 * norm_v2)
