"""Generate the README graphic from published results. Run python docs/overview.py."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

root = Path(__file__).resolve().parents[1]
def read(name):
    with (root / "results" / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file))

caps = [10000, 100, 50, 25, 10, 5, 1]
rows = read("coupling.csv")
outcomes = {(r["id"], int(r["bp"])): int(r["both"]) for r in rows}
assert all(int(r["feasible"]) == 1 for r in rows)
ids = sorted((r["id"] for r in read("histories.csv")),
             key=lambda i: (-sum(outcomes[i, c] for c in caps), i))
assert len(set(ids)) == 43 and len(rows) == len(outcomes) == len(ids) * len(caps)
for i in ids:
    assert [outcomes[i, c] for c in caps] == sorted(
        [outcomes[i, c] for c in caps], reverse=True)

navy, teal, ink, pale = "#102F45", "#007769", "#456175", "#D7E3EA"
fig = plt.figure(figsize=(12, 6.2), facecolor="#F7FAFC", dpi=160)
ax = fig.add_axes([0,0,1,1], xlim=(0,1200), ylim=(620,0))
ax.axis("off")
def text(x, y, msg, size=13, color=navy, bold=False, align="left"):
    ax.text(x, y, msg, fontsize=size, color=color, va="center", ha=align,
            family="DejaVu Sans", weight="bold" if bold else "normal")
ax.add_patch(Rectangle((0,0),1200,137,color=navy))
text(44,35,"A/B TESTING     /     43 ASOS EXPERIMENTS",11,"#85E0CA",True)
text(44,89,"Could either group lead among later entrants?",23,"white",True)
text(44,175,"Max. gap",13,ink,True)
text(240,175,"Each column represents one experiment",13,ink,True)
text(1152,175,"Either lead",13,ink,True,"right")
for j, cap in enumerate(caps):
    y = 216 + j*43
    label = "Unrestricted" if cap == 10000 else f"{cap / 100:.2f} pp"
    text(44,y,label,14,navy,cap==10)
    for k,i in enumerate(ids):
        x = 240 + k*18
        ax.add_patch(FancyBboxPatch((x,y-13),14,26,boxstyle="round,pad=0,rounding_size=2",
            linewidth=0,facecolor=teal if outcomes[i, cap] else pale))
    text(1152,y,f"{sum(outcomes[i, cap] for i in ids)} / 43",15,navy,True,"right")
for x,color,label in [(44,teal,"A or B could lead"),(344,pale,"One direction only")]:
    ax.add_patch(Rectangle((x,515),18,18,color=color))
    text(x+30,524,label,13,navy,True)
text(44,566,"The gap limits how much the groups’ response rates can differ among participants still pending at the cutoff.",12,ink)
text(44,595,"One-day checkpoint model through approximately day 14.   pp = percentage points.",12,ink)
fig.savefig(root / "docs" / "overview.png", dpi=160)
plt.close(fig)
