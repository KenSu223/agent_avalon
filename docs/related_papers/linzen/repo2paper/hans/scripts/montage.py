import sys, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
files = sorted(glob.glob(sys.argv[1] + "/*-*.png"))
sel = [f for f in files if int(f.split("-")[-1].split(".")[0]) in [int(x) for x in sys.argv[3].split(",")]]
n = len(sel)
fig, axes = plt.subplots(1, n, figsize=(4.2 * n, 6))
if n == 1:
    axes = [axes]
for ax, f in zip(axes, sel):
    ax.imshow(mpimg.imread(f)); ax.axis("off"); ax.set_title(f.split("/")[-1], fontsize=8)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=110)
