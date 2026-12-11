"""Train PlantVillage leaf-disease classifiers and write metrics/artifacts."""
from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "color"
MODELS = ROOT / "models"
ARTIFACTS = ROOT / "artifacts"
IMG = 224
BATCH = 64


def device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--epochs-baseline", type=int, default=6)
    p.add_argument("--epochs-head", type=int, default=4)
    p.add_argument("--epochs-finetune", type=int, default=2)
    p.add_argument("--fraction", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--data", type=Path, default=DATA)
    return p.parse_args()


def seed_all(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def make_loaders(data_dir: Path, fraction: float, seed: int):
    train_tf = transforms.Compose(
        [
            transforms.Resize((IMG, IMG)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.1),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    eval_tf = transforms.Compose(
        [
            transforms.Resize((IMG, IMG)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    # ImageFolder discovers class names from directory names.
    full = datasets.ImageFolder(data_dir)
    class_names = list(full.classes)
    n = len(full)
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    if fraction < 1.0:
        idx = idx[: max(1, int(n * fraction))]
    n = len(idx)
    n_train, n_val = int(0.70 * n), int(0.15 * n)
    splits = {
        "train": idx[:n_train],
        "val": idx[n_train : n_train + n_val],
        "test": idx[n_train + n_val :],
    }

    def loader(split: str, tf, shuffle: bool):
        ds = datasets.ImageFolder(data_dir, transform=tf)
        return DataLoader(
            Subset(ds, splits[split]),
            batch_size=BATCH,
            shuffle=shuffle,
            num_workers=2,
            pin_memory=False,
        )

    return (
        loader("train", train_tf, True),
        loader("val", eval_tf, False),
        loader("test", eval_tf, False),
        class_names,
        splits["test"],
        data_dir,
    )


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


def mobilenet(n_classes: int) -> models.MobileNetV2:
    m = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
    m.classifier[1] = nn.Linear(m.last_channel, n_classes)
    return m


@torch.no_grad()
def accuracy(model, loader, dev) -> float:
    model.eval()
    correct = total = 0
    for x, y in loader:
        x, y = x.to(dev), y.to(dev)
        pred = model(x).argmax(1)
        correct += (pred == y).sum().item()
        total += y.numel()
    return correct / max(1, total)


def train_epochs(model, train_loader, val_loader, epochs, lr, dev, tag: str):
    opt = torch.optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    best_val, best_state = -1.0, None
    patience, bad = 2, 0
    for epoch in range(1, epochs + 1):
        model.train()
        t0 = time.time()
        running = 0.0
        n = 0
        for x, y in train_loader:
            x, y = x.to(dev), y.to(dev)
            opt.zero_grad()
            loss = loss_fn(model(x), y)
            loss.backward()
            opt.step()
            running += loss.item() * y.size(0)
            n += y.size(0)
        val_acc = accuracy(model, val_loader, dev)
        print(
            f"[{tag}] epoch {epoch}/{epochs}  "
            f"loss={running / max(1, n):.4f}  val_acc={val_acc:.4f}  "
            f"({time.time() - t0:.0f}s)"
        )
        if val_acc > best_val:
            best_val, bad = val_acc, 0
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                print(f"[{tag}] early stop")
                break
    if best_state:
        model.load_state_dict(best_state)
    return best_val


@torch.no_grad()
def evaluate(model, loader, class_names, tag: str, dev, raw_paths=None):
    model.eval()
    y_true, y_pred = [], []
    for x, y in loader:
        pred = model(x.to(dev)).argmax(1).cpu().numpy()
        y_pred.extend(pred.tolist())
        y_true.extend(y.numpy().tolist())
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    labels = list(range(len(class_names)))
    report = classification_report(
        y_true,
        y_pred,
        labels=labels,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(cm, interpolation="nearest")
    ax.set_title(f"Confusion matrix — {tag}")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig(ARTIFACTS / f"confusion_{tag}.png", dpi=120)
    plt.close(fig)

    err_dir = ARTIFACTS / "errors" / tag
    err_dir.mkdir(parents=True, exist_ok=True)
    # Save a few misclassified originals using dataset paths when available.
    saved = 0
    if raw_paths is not None:
        for path, true_i, pred_i in raw_paths:
            if true_i == pred_i:
                continue
            img = Image.open(path).convert("RGB")
            safe_true = class_names[true_i].replace("/", "-")
            safe_pred = class_names[pred_i].replace("/", "-")
            img.save(err_dir / f"{saved}_true-{safe_true}_pred-{safe_pred}.jpg")
            saved += 1
            if saved >= 8:
                break

    return {
        "accuracy": float(report["accuracy"]),
        "macro_f1": float(report["macro avg"]["f1-score"]),
        "weighted_f1": float(report["weighted avg"]["f1-score"]),
        "classification_report": report,
        "y_true": y_true,
        "y_pred": y_pred,
    }


def main() -> None:
    args = parse_args()
    seed_all(args.seed)
    MODELS.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    if not args.data.is_dir():
        raise SystemExit(
            f"Dataset not found at {args.data}. "
            "Download PlantVillage color images into that folder "
            "(one subdirectory per class)."
        )

    dev = device()
    print("device:", dev)
    train_loader, val_loader, test_loader, class_names, test_idx, data_dir = make_loaders(
        args.data, args.fraction, args.seed
    )
    n_classes = len(class_names)
    (MODELS / "class_names.json").write_text(json.dumps(class_names, indent=2))
    print(f"classes={n_classes}  train/val/test batches={len(train_loader)}/{len(val_loader)}/{len(test_loader)}")

    # --- baseline ---
    baseline = SmallCNN(n_classes).to(dev)
    train_epochs(
        baseline, train_loader, val_loader, args.epochs_baseline, 1e-3, dev, "baseline"
    )
    torch.save(baseline.state_dict(), MODELS / "baseline.pt")

    # --- mobilenet head ---
    mobile = mobilenet(n_classes).to(dev)
    for p in mobile.features.parameters():
        p.requires_grad = False
    train_epochs(mobile, train_loader, val_loader, args.epochs_head, 1e-3, dev, "mobilenet-head")

    if args.epochs_finetune > 0:
        for p in mobile.features.parameters():
            p.requires_grad = True
        # freeze early blocks; train later features + classifier
        for p in mobile.features[:-3].parameters():
            p.requires_grad = False
        train_epochs(
            mobile, train_loader, val_loader, args.epochs_finetune, 1e-5, dev, "mobilenet-ft"
        )
    torch.save(mobile.state_dict(), MODELS / "mobilenet.pt")

    # Build (path, true, pred) for error gallery from test subset.
    raw = datasets.ImageFolder(data_dir)
    # Re-run test once for paths: map subset indices back to samples.
    def error_paths(model):
        model.eval()
        pairs = []
        eval_ds = datasets.ImageFolder(
            data_dir,
            transform=transforms.Compose(
                [
                    transforms.Resize((IMG, IMG)),
                    transforms.ToTensor(),
                    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
                ]
            ),
        )
        with torch.no_grad():
            for i in test_idx:
                x, y = eval_ds[i]
                pred = int(model(x.unsqueeze(0).to(dev)).argmax(1).item())
                if pred == y:
                    continue
                pairs.append((raw.samples[i][0], y, pred))
                if len(pairs) >= 8:
                    break
        return pairs

    print("Evaluating…")
    # For speed, only collect error paths for mobilenet (primary model).
    base_m = evaluate(baseline, test_loader, class_names, "baseline", dev)
    mobile_paths = error_paths(mobile)
    mobile_m = evaluate(mobile, test_loader, class_names, "mobilenet", dev, mobile_paths)

    counts = np.bincount(base_m["y_true"], minlength=n_classes)
    majority = float(counts.max() / max(1, counts.sum()))

    metrics = {
        "n_classes": n_classes,
        "class_names": class_names,
        "majority_baseline_accuracy": majority,
        "baseline": {
            "accuracy": base_m["accuracy"],
            "macro_f1": base_m["macro_f1"],
            "weighted_f1": base_m["weighted_f1"],
        },
        "mobilenet": {
            "accuracy": mobile_m["accuracy"],
            "macro_f1": mobile_m["macro_f1"],
            "weighted_f1": mobile_m["weighted_f1"],
        },
        "epochs": {
            "baseline": args.epochs_baseline,
            "head": args.epochs_head,
            "finetune": args.epochs_finetune,
        },
        "fraction": args.fraction,
        "device": str(dev),
    }
    (ARTIFACTS / "classification_report_baseline.json").write_text(
        json.dumps(base_m["classification_report"], indent=2)
    )
    (ARTIFACTS / "classification_report_mobilenet.json").write_text(
        json.dumps(mobile_m["classification_report"], indent=2)
    )
    (ARTIFACTS / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps({k: metrics[k] for k in metrics if k != "class_names"}, indent=2))

    assert mobile_m["accuracy"] > majority, "MobileNet no better than majority class"
    assert mobile_m["accuracy"] >= base_m["accuracy"] - 0.02, (
        "MobileNet unexpectedly worse than small CNN"
    )
    print("Self-check passed.")


if __name__ == "__main__":
    main()
