"""Streamlit demo: upload a leaf photo, get top-3 disease predictions."""
from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"
IMG = 224


class SmallCNN(nn.Module):
    def __init__(self, n_classes: int):
        super().__init__()
        blocks = []
        in_ch = 3
        for out_ch in (32, 64, 128, 256):
            blocks += [
                nn.Conv2d(in_ch, out_ch, 3, padding=1),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
            ]
            in_ch = out_ch
        self.features = nn.Sequential(*blocks)
        self.head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Dropout(0.3),
            nn.Linear(256, n_classes),
        )

    def forward(self, x):
        return self.head(self.features(x))


def build_model(name: str, n_classes: int) -> nn.Module:
    if name == "baseline":
        return SmallCNN(n_classes)
    m = models.mobilenet_v2(weights=None)
    m.classifier[1] = nn.Linear(m.last_channel, n_classes)
    return m


@st.cache_resource
def load_bundle(name: str):
    names_path = MODELS / "class_names.json"
    weights = MODELS / f"{name}.pt"
    if not names_path.exists() or not weights.exists():
        return None, []
    class_names = json.loads(names_path.read_text())
    model = build_model(name, len(class_names))
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.eval()
    return model, class_names


TF = transforms.Compose(
    [
        transforms.Resize((IMG, IMG)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]
)


def main() -> None:
    st.set_page_config(page_title="Plant Leaf Disease Detector", layout="centered")
    st.title("Plant Leaf Disease Detection")
    st.caption("DPS970 final project — prototype only, not an agronomic diagnosis.")

    choice = st.sidebar.radio(
        "Model",
        ["mobilenet", "baseline"],
        format_func=lambda x: {
            "mobilenet": "MobileNetV2 (transfer learning)",
            "baseline": "Small CNN (from scratch)",
        }[x],
    )

    model, class_names = load_bundle(choice)
    if model is None:
        st.error("No trained weights found. Run `python train.py` first.")
        st.stop()

    uploaded = st.file_uploader("Upload a single leaf photo", type=["jpg", "jpeg", "png"])
    if not uploaded:
        st.info("Upload a clear photo of one leaf on a plain background for best results.")
        return

    image = Image.open(uploaded).convert("RGB")
    st.image(image, caption="Input", use_container_width=True)

    with torch.no_grad():
        logits = model(TF(image).unsqueeze(0))
        probs = torch.softmax(logits, dim=1)[0]

    top = torch.topk(probs, k=min(3, len(class_names)))
    st.subheader("Top-3 predictions")
    for i, (score, idx) in enumerate(zip(top.values.tolist(), top.indices.tolist()), 1):
        label = class_names[idx].replace("___", " — ").replace("_", " ")
        st.write(f"**{i}. {label}** — {score * 100:.1f}%")
        st.progress(float(score))


if __name__ == "__main__":
    main()
