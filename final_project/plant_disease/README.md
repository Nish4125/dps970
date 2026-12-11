# Plant Leaf Disease Detection (DPS970)

Upload a leaf photo → get the predicted crop/disease with confidence. Compares a small CNN trained from scratch against MobileNetV2 transfer learning on [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset) (~54k colour leaf images, 38 classes).

## Setup

```bash
cd final_project/plant_disease
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Dataset

Place (or symlink) PlantVillage **color** images at `data/color/` with one folder per class:

```bash
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/spMohanty/PlantVillage-Dataset data/PlantVillage-Dataset
cd data/PlantVillage-Dataset && git sparse-checkout set raw/color && cd ../..
ln -sfn PlantVillage-Dataset/raw/color data/color
```

## Train

```bash
python train.py
# smoke test:
python train.py --fraction 0.05 --epochs-baseline 2 --epochs-head 2 --epochs-finetune 1
```

Writes `models/*.pt`, `models/class_names.json`, `artifacts/metrics.json`, confusion matrices, and misclassified samples.

## Demo

```bash
streamlit run app.py
```

## Notes

- Predictions are a first-pass aid, not an expert diagnosis.
- Lab photos on plain backgrounds; real field photos will score lower.
- Uses PyTorch (MPS on Apple Silicon when available).
- `models/*.pt` (~10 MB) are committed so the demo runs without retraining.
