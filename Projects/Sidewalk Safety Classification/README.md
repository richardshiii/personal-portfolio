# Sidewalk Safety Classification

Classifying Boston 311 sidewalk photos as **needs repair** or **repaired** with PyTorch transfer learning, then finding out *why* the model fails.

**Best model:** fine-tuned EfficientNet-B0 · **0.824 ROC-AUC** · **81% recall** on broken sidewalks · **91% recall** at a safety-tuned threshold

---

## Why this project

Broken sidewalks are a trip hazard for seniors, wheelchair users, and people with low vision. Cities receive thousands of resident reports with photos. A model that flags which photos show a sidewalk that still needs repair could help prioritize inspections.

## Data

2,435 photos from Boston 311 sidewalk-repair cases:

- **`reported`** (1,218): the resident's photo when filing the complaint
- **`closed`** (1,217): the city crew's photo when closing the case

Nearly every case has one photo of each, so most sidewalks appear twice: before and after. The images aren't included in this repo (see [Setup](#setup)).

## Results

Test set: 362 images from cases the model never saw during training.

| Model | Accuracy | Recall | Precision | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| Small CNN from scratch (baseline) | 0.550 | 0.776 | 0.538 | 0.635 | 0.584 |
| EfficientNet-B0 frozen features + logistic regression | 0.743 | 0.760 | 0.739 | 0.749 | 0.812 |
| **EfficientNet-B0 fine-tuned** | **0.757** | **0.814** | 0.734 | **0.772** | **0.824** |
| Fine-tuned, threshold tuned for ≥ 90% recall | 0.680 | 0.913 | 0.625 | 0.742 | 0.824 |

**Recall on "needs repair" is the headline metric.** A missed hazard costs far more than a false alarm. Tuning the decision threshold on the validation set lifts recall to 91%, at the cost of more false alarms (precision 63%).

## Key findings

**1. Transfer learning is what makes this work.** A CNN trained from scratch on ~1,700 photos was barely better than a coin flip (0.58 AUC). Pretrained ImageNet features alone reached 0.81 AUC, and fine-tuning added a little more.

**2. Many errors come from the labels, not the model.** I reviewed the 50 predictions the model was most confidently wrong about. 21 trace back to labels that don't match the photo: cases closed with the sidewalk still damaged, residents photographing a temporary gravel or asphalt fix, before/after photos that look almost identical, and photos that don't show a sidewalk. *Case status* isn't the same as *sidewalk condition*.

![Causes of the 50 most confident errors](docs/figures/error_causes.png)

**3. Grad-CAM shows what the model looks at.** On the confident correct predictions shown here, the heat map mostly falls on the damaged area. On errors it locks onto repair seams, gravel fill, and close-up framing.

![Grad-CAM on correct and incorrect predictions](docs/figures/gradcam_examples.png)

**4. The model partly learned a shortcut.** Resident photos are high-resolution (median 1.8 MP); crew photos were saved at 0.2 MP. Every image is resized to the same size before training, but low-resolution originals still look softer. Broken sidewalks in low-resolution photos were missed **33%** of the time, vs **17%** for high-resolution ones.

## Approach

| Step | What was done | Notebook |
| --- | --- | --- |
| Leak-proof split | Split **by case**, so a sidewalk's before and after photos always land in the same split. 32 groups of duplicate photos were merged, and `assert`s check that no case or photo crosses splits. 70/15/15 train/val/test. | [01](notebooks/01_data_exploration.ipynb) |
| Shortcut check | Compared resolution, file size, EXIF tags and color between classes. Resolution differed sharply, so every image is resized to a common size up front. | [01](notebooks/01_data_exploration.ipynb) |
| Augmentation | Random resized crop, horizontal flip, ±10° rotation, color jitter (training set only) | [01](notebooks/01_data_exploration.ipynb), [02](notebooks/02_modeling.ipynb) |
| Models | (1) 4-block CNN from scratch, (2) frozen EfficientNet-B0 + logistic regression, (3) EfficientNet-B0 fine-tuned in two stages (head only, then full network) with AdamW, cosine schedule, label smoothing and early stopping | [02](notebooks/02_modeling.ipynb) |
| Evaluation | Recall, precision, F1, ROC-AUC; threshold chosen on validation; test set scored once | [02](notebooks/02_modeling.ipynb) |
| Error analysis | 50 most confident errors reviewed by hand with Grad-CAM; error rate by original image resolution | [03](notebooks/03_error_analysis.ipynb) |

## What I'd do next

1. **Relabel by what the photo shows** (damaged / not damaged) instead of using case status, and drop cases closed as "referred" or "no action". The error analysis suggests this would raise the ceiling more than a bigger model.
2. **Remove the sharpness shortcut**: downscale every photo to the crew-photo resolution and re-save as JPEG before training; add blur and JPEG-compression augmentation.
3. **Crop to the sidewalk** with a segmentation model, so cones, cars and people can't drive the prediction.
4. **Add a "repaired patch" class**, since fresh asphalt and crack sealant are the most common false alarm.

## Project structure

```
├── notebooks/
│   ├── 01_data_exploration.ipynb   # data overview, shortcut checks, preprocessing, case-level split
│   ├── 02_modeling.ipynb           # three models, metric choice, threshold tuning, test results
│   ├── 03_error_analysis.ipynb     # 50 errors with Grad-CAM, causes, resolution check, fixes
│   └── error_review.csv            # manual cause label for each reviewed error
├── src/sidewalk.py                 # dataset class and shared helpers
├── scripts/
│   ├── prepare_images.py           # raw photos -> data/images (EXIF rotation + resize)
│   └── make_readme_figures.py      # regenerates docs/figures/
├── data/
│   ├── original_image_meta.csv     # original size of every photo
│   └── splits.csv                  # train / val / test assignment
├── outputs/                        # predictions and test results from notebook 02
├── docs/
│   ├── figures/                    # README figures
│   └── literature_review.md        # 15 related papers
└── requirements.txt
```

## Setup

```bash
conda create -n sidewalk python=3.11 -y
conda activate sidewalk
pip install -r requirements.txt
python -m ipykernel install --user --name sidewalk --display-name "Python (sidewalk)"

# Prepare images from the original photo archive (not included in the repo)
python scripts/prepare_images.py --src /path/to/sidewalk.zip

jupyter lab
```

Run the notebooks in order (01 → 02 → 03) using the **Python (sidewalk)** kernel. They use an NVIDIA GPU (`cuda`) or Apple Silicon GPU (`mps`) when available. Notebook 02 takes about 7 minutes on an M1 Pro. EfficientNet-B0 ImageNet weights download automatically through `timm` on first run.

## Tech stack

Python · PyTorch · torchvision · timm · scikit-learn · pandas · NumPy · Matplotlib · Pillow · Jupyter

## References

Related work on sidewalk accessibility, pavement damage detection, and the methods used here: [docs/literature_review.md](docs/literature_review.md).

Photos originate from the City of Boston's [311 Service Requests](https://data.boston.gov/dataset/311-service-requests) open data.

## Author

Kewei (Richard) Shi. Originally built for ALY 6980 (Northeastern University, 2020); rebuilt in 2026 with PyTorch.
