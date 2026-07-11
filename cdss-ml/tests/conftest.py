"""
Trains a tiny model (few estimators, small synthetic sample) once per test
session so tests exercise the real preprocessing/inference/SHAP wiring
without paying for the full 800-tree, 4-class-minute training run.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from training.generate_synthetic_data import generate
from training.train import train


@pytest.fixture(scope="session")
def small_model_dir(tmp_path_factory):
    tmp_dir = tmp_path_factory.mktemp("cliniq_test_model")
    data_path = tmp_dir / "synthetic.csv"
    generate(samples_per_disease=15, seed=1, output_path=data_path)

    import training.train as train_module

    original_model_dir = train_module.MODEL_DIR
    original_synthetic_path = train_module.SYNTHETIC_DATA_PATH
    train_module.MODEL_DIR = tmp_dir / "model"
    train_module.SYNTHETIC_DATA_PATH = data_path
    try:
        train(n_estimators=20, max_depth=3)
    finally:
        train_module.MODEL_DIR = original_model_dir
        train_module.SYNTHETIC_DATA_PATH = original_synthetic_path

    return tmp_dir / "model"
