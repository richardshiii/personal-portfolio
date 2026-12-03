# Sidewalk Safety Classification: Flagging Unsafe Sidewalks from Boston 311 Photos
---
## Summary
Built an image classifier that flags Boston sidewalk photos still needing repair. A fine-tuned EfficientNet-B0 reached 0.82 ROC-AUC and 91% recall at a safety-tuned threshold. Error analysis with Grad-CAM showed that 21 of the 50 most confident mistakes came from labels that didn't match the photo, which points to data quality, not model size, as the next lever.

---
## Problem
Broken sidewalks are a trip hazard for seniors, wheelchair users and people with low vision. Boston's 311 system collects a resident's photo when a sidewalk problem is reported and a crew photo when the case is closed. The goal: classify a photo as **needs repair** or **repaired**, prioritizing recall so hazards aren't missed.

---
## Dataset
2,435 photos from 1,218 Boston 311 sidewalk cases. Nearly every case has a "before" (resident) and an "after" (crew) photo of the same sidewalk.

---
## Approach
1. Split train/validation/test **by case** and merged duplicate photos, so no sidewalk appears in two splits.
2. Found that the classes differ sharply in resolution (1.8 MP phone photos vs 0.2 MP crew photos), a shortcut unrelated to sidewalk condition, and resized every image to a common size before training.
3. Compared a CNN trained from scratch, frozen EfficientNet-B0 features with logistic regression, and a two-stage fine-tuned EfficientNet-B0.
4. Chose recall on "needs repair" as the headline metric and tuned the decision threshold on validation for at least 90% recall.
5. Reviewed the 50 most confident errors by hand with Grad-CAM heat maps, and measured error rates by original image resolution.

---
## Results
- CNN from scratch: 0.58 ROC-AUC (near chance). Frozen pretrained features: 0.81. Fine-tuned EfficientNet-B0: **0.82 ROC-AUC, 0.76 accuracy, 81% recall**.
- At the safety-tuned threshold: **91% recall** with 63% precision.
- 21 of the 50 most confident errors trace to labels that don't match the photo: cases closed with damage remaining, temporary fixes, and near-identical before/after photos.
- Broken sidewalks in low-resolution photos were missed twice as often (33% vs 17%), evidence the model partly learned image sharpness as a shortcut.

---
## Next Steps
Relabel by photo content, equalize image quality before training, crop to the sidewalk with segmentation, and add a "repaired patch" class.

---
## Tools
Python, PyTorch, torchvision, timm, scikit-learn, pandas, Matplotlib, Jupyter

See [README.md](README.md) for full results, figures, notebooks and setup instructions.
