# DPS970 Final Project — Plant Leaf Disease Detection

Group project: classify a leaf photo into one of 38 PlantVillage crop/disease classes using deep learning, with a Streamlit demo.

| Piece | Location |
|---|---|
| Proposal | [Group_Proposal_Plant_Leaf_Disease_Detection.docx](Group_Proposal_Plant_Leaf_Disease_Detection.docx) |
| Code + training | [plant_disease/](plant_disease/) |
| Written report | [report/Final_Report.md](report/Final_Report.md) |
| Presentation prompt (for Claude) | [presentation/CLAUDE_PRESENTATION_PROMPT.md](presentation/CLAUDE_PRESENTATION_PROMPT.md) |

## Quick start

```bash
cd plant_disease
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./download_data.sh          # ~1.7 GB PlantVillage colour images
python train.py             # writes models/ + artifacts/
streamlit run app.py
```

Trained weights (`models/*.pt`, ~10 MB) are committed so `streamlit run app.py` works after clone without retraining. Retrain only if you change the pipeline.

## Recording

1. Paste `presentation/CLAUDE_PRESENTATION_PROMPT.md` into Claude to generate the slide deck (script is in presenter notes).
2. Screen-record with QuickTime: slides, then a live Streamlit upload of 1–2 leaves.
3. Link the recording from this README or a GitHub Release.
