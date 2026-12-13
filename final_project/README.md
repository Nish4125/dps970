# DPS970 Final Project — Plant Leaf Disease Detection

Group project: classify a leaf photo into one of 38 PlantVillage crop/disease classes using deep learning, with a Streamlit demo.

| Piece | Location |
|---|---|
| Proposal | [Group_Proposal_Plant_Leaf_Disease_Detection.docx](Group_Proposal_Plant_Leaf_Disease_Detection.docx) |
| Code + training | [plant_disease/](plant_disease/) |
| Written report | [report/Final_Report.md](report/Final_Report.md) |
| Presentation | [Google Slides](https://docs.google.com/presentation/d/1eVdGZBRiv209vWQi7osFQItpkJMBZFMa/edit?usp=sharing) |

## Quick start

```bash
cd plant_disease
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./download_data.sh          # ~1.7 GB PlantVillage colour images (retrain only)
streamlit run app.py        # uses committed models/*.pt
```

Trained weights (`models/*.pt`, ~10 MB) are committed so the demo runs after clone without retraining.

## Recording

1. Open the [Google Slides deck](https://docs.google.com/presentation/d/1eVdGZBRiv209vWQi7osFQItpkJMBZFMa/edit?usp=sharing) (presenter notes have the script).
2. Screen-record with QuickTime: slides, then a live Streamlit upload of 1–2 leaves.
3. Link the recording here or on a GitHub Release when ready.
