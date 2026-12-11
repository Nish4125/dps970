# Prompt for Claude — DPS970 final project slides

Copy everything below the line into Claude. Ask it to generate a **PowerPoint or Google Slides** deck. Do **not** put the spoken script on the slide faces — it must go in **presenter / speaker notes**.

---

You are an expert presentation designer for a senior undergrad AI course (Seneca Polytechnic, DPS970 — AI for Software Developers).

## Deliverable

Create an **8–10 slide** presentation for a **~6–8 minute** recorded group demo.

**Hard rules**

1. Every slide must have a **full spoken script in the presenter/speaker notes** (complete sentences the presenter can read almost verbatim). Slide faces stay sparse: short title + 3–5 bullets or one figure.
2. Academic / clean look. No purple “AI” gradients, no neon, no emoji clutter, no fake 3D.
3. Use the **real metrics below** — do not invent better numbers.
4. Leave group member names/student numbers as placeholders where noted.
5. Total spoken time across all notes ≈ **6–8 minutes**. Put an approximate timing cue at the top of each slide’s notes, e.g. `[0:00–0:40]`.

## Project facts (use exactly)

- **Title:** Plant Leaf Disease Detection Using Deep Learning  
- **Course:** DPS970 — AI for Software Developers  
- **Team:** Nish Patel ([Student Number]), [Member 2 Name] ([#]), [Member 3 Name] ([#]), [Member 4 Name] ([#])  
- **Problem:** Farmers/gardeners need a quick first guess of crop disease from a leaf photo.  
- **Approach:** Compare a small CNN trained from scratch vs MobileNetV2 with ImageNet transfer learning.  
- **Dataset:** PlantVillage colour set — ~54,305 images, **38** classes, 14 crops. Lab-style plain backgrounds.  
  Source: https://github.com/spMohanty/PlantVillage-Dataset  
- **App:** Streamlit — upload leaf → top-3 predictions + confidence. Disclaimer: not a diagnosis.  
- **Stack:** Python, PyTorch, torchvision, scikit-learn, matplotlib, Streamlit. Trained on Apple MPS.  
- **Split:** 70 / 15 / 15 train/val/test. Input 224×224. Augment: flip, rotation, brightness.  
- **Training:** Small CNN 5 epochs; MobileNet head 3 epochs + fine-tune 2 epochs.

### Test results (held-out)

| Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|
| Majority-class baseline | 10.2% | — | — |
| Small CNN (from scratch) | 91.4% | 0.888 | 0.913 |
| MobileNetV2 (transfer) | **97.5%** | **0.970** | **0.975** |

- Hardest MobileNet class (lowest F1): Tomato Early blight ≈ 0.82 (confused with other tomato diseases).  
- Several distinctive/healthy classes reach F1 = 1.0 on this split.  
- Main limitation: lab photos ≠ field photos.

Figures available in the repo (attach or describe placeholders if you cannot embed files):

- `final_project/report/figures/confusion_baseline.png`  
- `final_project/report/figures/confusion_mobilenet.png`  
- Misclassified examples under `final_project/plant_disease/artifacts/errors/mobilenet/`

## Required slide outline

1. **Title** — project name, course, team placeholders.  
2. **Problem** — why leaf disease recognition matters; who the user is.  
3. **Why AI?** — why rules fail; what CNNs learn; ethical note (aid, not diagnosis).  
4. **Dataset** — PlantVillage size, 38 classes, lab vs field caveat.  
5. **Approach** — two-model comparison diagram/bullets; preprocessing; Streamlit demo.  
6. **Results** — the metrics table; call out the transfer-learning gap (91.4% → 97.5%).  
7. **Errors & confusion** — show/describe MobileNet confusion matrix; tomato early-blight example.  
8. **Live demo cue** — what the audience will see in the Streamlit recording (upload → top-3).  
9. **Limitations & next steps** — field photos, imbalance, severity/treatment out of scope.  
10. **Q&A / Thanks** — repo path `final_project/` on GitHub `Nish4125/dps970`.

You may merge slides 6–7 or 8–9 if needed to stay at 8–10 slides total.

## Presenter-notes script requirements

For **each** slide, write notes that:

- Open with a timing tag `[m:ss–m:ss]`  
- Are speakable out loud (no “see bullet 2”)  
- Include transition lines into the next slide  
- On the Results slide, explicitly say both accuracies and that MobileNet wins because of pretrained features  
- On the Demo slide, narrate clicking upload and reading the top prediction  
- On Limitations, say clearly that PlantVillage accuracy will overstate real-world phone-photo performance  

Also append a final section in your reply titled **Recording checklist** with 5 bullets for the student: open slides → start QuickTime screen record → talk through slides → switch to Streamlit → upload 1–2 leaves → stop and export.

## Output format

1. Generate the slide deck file if your tools allow (PPTX preferred), **or** give a slide-by-slide blueprint that paste cleanly into Google Slides / PowerPoint.  
2. Either way, include the **full presenter notes text under every slide**.  
3. Do not omit the spoken script.
