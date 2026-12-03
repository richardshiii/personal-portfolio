"""Regenerate the two README figures (docs/figures/).

Run after notebooks 02 and 03:  python scripts/make_readme_figures.py
"""
import sys, numpy as np, pandas as pd, torch, torch.nn.functional as F, timm
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import torchvision.transforms as T
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sidewalk import load_image, IMAGENET_MEAN, IMAGENET_STD
U = str(ROOT); IMG = str(ROOT / "data" / "images"); OUT = ROOT / "docs" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"; BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK})

# ---- Figure 1: error causes, stacked horizontal bars ----
r = pd.read_csv(f"{U}/notebooks/error_review.csv")
r["type"] = np.where(r.label_name == "reported", "Missed hazard", "False alarm")
c = r.groupby(["cause", "type"]).size().unstack(fill_value=0)[["False alarm", "Missed hazard"]]
c = c.loc[c.sum(axis=1).sort_values().index]
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=150)
y = np.arange(len(c)); left = np.zeros(len(c))
for col, color in [("False alarm", BLUE), ("Missed hazard", ORANGE)]:
    v = c[col].values
    ax.barh(y, v, left=left, color=color, height=0.62, edgecolor="white", linewidth=1.5, label=col)
    left += v
for i, t in enumerate(left):
    ax.text(t + 0.15, i, str(int(t)), va="center", fontsize=9, color=INK2)
ax.set_yticks(y, c.index); ax.set_xlabel("Images (of the 50 most confident errors)")
ax.xaxis.grid(True, color=GRID, linewidth=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID); ax.tick_params(axis="y", length=0)
ax.legend(loc="lower right", frameon=False)
fig.suptitle("Why the model was confidently wrong (50 errors reviewed)", x=0.02, ha="left", fontsize=12, fontweight="bold")
fig.tight_layout(); fig.savefig(OUT / "error_causes.png", facecolor="white"); plt.close(fig)

# ---- Figure 2: Grad-CAM examples ----
m = timm.create_model("efficientnet_b0", pretrained=False, num_classes=2)
m.load_state_dict(torch.load(f"{U}/models/efficientnet_b0_sidewalk.pt", map_location="cpu")); m.eval()
acts = {}
m.bn2.register_forward_hook(lambda mod, i, o: acts.__setitem__("a", o))
m.bn2.register_full_backward_hook(lambda mod, gi, go: acts.__setitem__("g", go[0]))
tf = T.Compose([T.Resize(256), T.CenterCrop(224), T.ToTensor(), T.Normalize(IMAGENET_MEAN, IMAGENET_STD)])
vt = T.Compose([T.Resize(256), T.CenterCrop(224)])
def cam(f):
    im = load_image(f"{IMG}/{f}"); x = tf(im).unsqueeze(0).requires_grad_(True)
    out = m(x); p = torch.softmax(out, 1)[0, 1].item(); cls = int(p >= 0.5)
    m.zero_grad(); out[0, cls].backward()
    w = acts["g"].mean((2, 3), keepdim=True); h = F.relu((w * acts["a"]).sum(1, keepdim=True))
    h = F.interpolate(h, size=(224, 224), mode="bilinear")[0, 0].detach().numpy()
    return np.asarray(vt(im)), (h - h.min()) / (h.max() - h.min() + 1e-8), p
preds = pd.read_csv(f"{U}/outputs/predictions_effnet.csv")
right = preds[(preds.label == 1) & (preds.split == "test")].sort_values("p_reported", ascending=False).filename.head(3).tolist()
wrong = ["closed-1032.jpg", "reported-423.jpg", "closed-192.jpg"]
notes = {"closed-1032.jpg": "Repaired, called broken:\nsealant line read as a crack", "reported-423.jpg": "Broken, called repaired:\ngravel fill + cone", "closed-192.jpg": "Repaired, called broken:\nclose-up framing"}
fig, axes = plt.subplots(2, 6, figsize=(12, 4.9), dpi=150)
for j, f in enumerate(right + wrong):
    img, h, p = cam(f)
    axes[0, j].imshow(img); axes[1, j].imshow(img); axes[1, j].imshow(h, cmap="inferno", alpha=0.45)
    ttl = f"Broken, called broken\nP(needs repair) = {p:.2f}" if j < 3 else f"{notes[f]}\nP(needs repair) = {p:.2f}"
    axes[0, j].set_title(ttl, fontsize=8.5, color=INK if j < 3 else "#b23a00")
    for a in axes[:, j]: a.axis("off")
fig.text(0.26, 0.955, "Correct predictions (heat = where the model looked)", ha="center", fontsize=11, fontweight="bold")
fig.text(0.76, 0.955, "Confident errors", ha="center", fontsize=11, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT / "gradcam_examples.png", facecolor="white"); plt.close(fig)
print("Saved figures to", OUT)
