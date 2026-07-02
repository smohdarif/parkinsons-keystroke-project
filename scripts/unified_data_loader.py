import pandas as pd
import numpy as np
import os
import re

# We'll use the existing nqDataLoader for MIT files
import sys
sys.path.append(os.path.abspath("data/neuroQWERTY(raw downloaded data from kaggle)/"))
import nqDataLoader as nq

class UnifiedDataLoader:
    @staticmethod
    def load_mit(file_path):
        # Existing logic for MIT files
        keyPressed, htArr, pressArr, releaseArr = nq.getDataFiltHelper(file_path)
        return keyPressed, htArr, pressArr, releaseArr

    @staticmethod
    def load_ikdd(file_path):
        # IKDD parsing logic
        # Based on structure: feature-value,val1,val2,...
        # We need to extract hold times.
        # "When y has the value 0, then the feature is keystroke duration"

        dataHT = []
        with open(file_path, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) < 2: continue
                feature = parts[0]
                if feature.endswith('-0'):
                    # This is a duration feature
                    values = [float(v) for v in parts[1:] if v.strip()]
                    dataHT.extend(values)

        # IKDD does not provide explicit press/release times,
        # so we have to synthesize them or skip features needing them.
        # For HT-based features, we can just return HT.
        # This will need changes to extract_features to handle missing pressArr.

        htArr = np.array(dataHT)
        # Placeholder for pressArr, as it's not provided by IKDD format
        pressArr = np.linspace(0, len(htArr), len(htArr))
        return np.zeros(len(htArr)), htArr, pressArr, np.zeros(len(htArr))

    @staticmethod
    def load(file_path):
        if file_path.endswith('.csv'):
            return UnifiedDataLoader.load_mit(file_path)
        elif file_path.endswith('.txt'):
            return UnifiedDataLoader.load_ikdd(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
