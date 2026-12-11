# Plant Leaf Disease Detection Using Deep Learning

**Course:** DPS970 — AI for Software Developers  
**Project:** Final group project  
**Members:** Nish Patel ([Student Number]); [Member 2]; [Member 3]; [Member 4]

## 1. Problem

Plant diseases cut crop yields. Early signs often show on leaves, but recognizing them by eye takes experience that many small growers do not have. This project builds a prototype that takes a photo of a single leaf and predicts the crop and condition (a specific disease or healthy), with a confidence score.

## 2. Why AI?

Leaf diseases differ in colour, texture, and spot patterns that are hard to capture with fixed IF–THEN rules. A convolutional neural network learns those visual features from labelled examples. We compare:

1. a **small CNN trained from scratch**, and  
2. **MobileNetV2** pretrained on ImageNet, then adapted to PlantVillage (transfer learning).

Predictions are a first-pass aid, not a replacement for expert diagnosis.

## 3. Dataset and preprocessing

- **Source:** [PlantVillage colour images](https://github.com/spMohanty/PlantVillage-Dataset) (~54,305 photos, **38** classes across 14 crops).
- **Split:** 70% train / 15% validation / 15% test (shuffled, seed 42).
- **Input size:** 224×224.
- **Train augmentations:** horizontal flip, ±15° rotation, mild brightness jitter.
- **Normalization:** ImageNet mean/std (required by MobileNetV2; also used for the baseline).

Images are mostly single leaves on plain backgrounds. That is a known limitation for real field photos.

## 4. Models and training

| Model | Setup | Epochs |
|---|---|---|
| Small CNN | 4 conv blocks → global average pool → dense(38) | 5 |
| MobileNetV2 | Frozen ImageNet backbone → train classifier head, then light fine-tune of late layers | 3 + 2 |

- **Framework:** PyTorch (Apple MPS on an M3 Mac).
- **Loss / optimizer:** cross-entropy / Adam (1e-3 head, 1e-5 fine-tune).
- **Early stopping:** patience 2 on validation accuracy (used where applicable).

Code: `final_project/plant_disease/train.py`. Demo: `streamlit run app.py`.

## 5. Results

Test-set metrics (held-out 15%):

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|
| Majority-class baseline | 10.2% | — | — |
| Small CNN (from scratch) | **91.4%** | 0.888 | 0.913 |
| MobileNetV2 (transfer) | **97.5%** | 0.970 | 0.975 |

Transfer learning clearly beats training from scratch and both beat the majority-class baseline (~10%).

Confusion matrices:

![Baseline confusion matrix](figures/confusion_baseline.png)

![MobileNetV2 confusion matrix](figures/confusion_mobilenet.png)

Hardest class for MobileNetV2 (lowest F1): **Tomato — Early blight** (F1 ≈ 0.82), often confused with other tomato leaf diseases (late blight, Septoria, yellow leaf curl). Several healthy / distinctive classes reach F1 = 1.0 on this test split.

## 6. Demo

The Streamlit app lets a user upload a leaf photo, choose MobileNetV2 or the small CNN, and see the **top-3** classes with confidence bars. A short disclaimer states that this is not an agronomic diagnosis.

## 7. Limitations

1. PlantVillage leaves are photographed under controlled conditions; cluttered field photos will score lower.  
2. Class imbalance exists (supports vary widely); we report macro F1 as well as accuracy.  
3. Closely related tomato diseases remain the main error source.  
4. The system does not estimate severity or recommend treatment.

## 8. Conclusion and future work

A lightweight MobileNetV2 classifier reaches about **97.5%** test accuracy on 38 PlantVillage classes and is usable in a small Streamlit prototype. Next steps: test on real phone photos, add confidence thresholding / “uncertain” output, and optionally distill to a mobile-friendly model.

## 9. How to run

```bash
cd final_project/plant_disease
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# data already needed only to retrain; weights are in models/
streamlit run app.py
# retrain:
# ./download_data.sh && python train.py
```

Repository: `https://github.com/Nish4125/dps970` (under `final_project/`).
