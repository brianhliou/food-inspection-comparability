import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

SURFACE="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; BLUE="#2a78d6"; MUTED="#9a9994"

years=list(range(2014,2026))
vals=[4.08,3.73,4.97,5.02,3.63,1.42,1.21,0.74,0.95,0.93,1.01,1.07]
insp=[("A",7.90,1.42),("B",5.17,1.27),("C",4.32,1.10),("D",3.89,2.09),
      ("E",3.60,0.91),("F",2.65,0.90),("G",1.43,0.81),("H",1.02,0.93)]

fig,(ax1,ax2)=plt.subplots(1,2,figsize=(11,4.4),facecolor=SURFACE,
                           gridspec_kw={"width_ratios":[1.55,1]})
for ax in (ax1,ax2):
    ax.set_facecolor(SURFACE)
    for s in ("top","right"): ax.spines[s].set_visible(False)
    for s in ("left","bottom"):
        ax.spines[s].set_color("#d8d7d2"); ax.spines[s].set_linewidth(1)
    ax.tick_params(colors=INK2,labelsize=9,length=0)

# --- panel 1: the year series
ax1.axvspan(2018.5,2025.5,color="#eef2f6",zorder=0)
ax1.grid(axis="y",color="#e8e7e2",linewidth=1,zorder=1)
ax1.set_axisbelow(True)
ax1.plot(years,vals,color=BLUE,linewidth=2,marker="o",markersize=5.5,
         markerfacecolor=BLUE,markeredgecolor=SURFACE,markeredgewidth=1.5,zorder=3)
ax1.axvline(2018.5,color=INK2,linewidth=1,linestyle=(0,(4,3)),zorder=2)
ax1.annotate("4.30 average",xy=(2016.1,5.5),color=INK,fontsize=9.5,ha="center")
ax1.annotate("1.11 average",xy=(2022.0,1.75),color=INK,fontsize=9.5,ha="center")
ax1.annotate("2019",xy=(2018.62,5.35),color=INK2,fontsize=9)
ax1.set_ylim(0,5.9); ax1.set_xlim(2013.4,2025.6)
ax1.yaxis.set_major_locator(MultipleLocator(1))
ax1.set_xticks([2014,2016,2018,2020,2022,2024])
ax1.set_title("Violations per routine inspection, Marin County CA",
              color=INK,fontsize=11.5,loc="left",pad=12)

# --- panel 2: slope chart, all eight inspectors
for _,a,b in insp:
    ax2.plot([0,1],[a,b],color=BLUE,linewidth=2,alpha=.75,
             marker="o",markersize=6,markerfacecolor=BLUE,
             markeredgecolor=SURFACE,markeredgewidth=1.5,zorder=3)
ax2.annotate("7.90",xy=(-0.06,7.90),ha="right",va="center",color=INK,fontsize=9.5)
ax2.annotate("1.42",xy=(1.07,1.42),ha="left",va="center",color=INK,fontsize=9.5)
ax2.annotate("all eight fall\n69% pooled",xy=(1.07,4.6),ha="left",va="center",
             color=INK2,fontsize=9.5,linespacing=1.5)
ax2.set_xlim(-0.42,1.72); ax2.set_ylim(0,8.7)
ax2.set_xticks([0,1]); ax2.set_xticklabels(["through 2018","2019 onward"],fontsize=9.5,color=INK2)
ax2.yaxis.set_major_locator(MultipleLocator(2))
ax2.grid(axis="y",color="#e8e7e2",linewidth=1,zorder=1); ax2.set_axisbelow(True)
ax2.set_title("The same eight inspectors, before and after",
              color=INK,fontsize=11.5,loc="left",pad=12)

fig.text(0.008,0.015,"Routine inspections only. Same 1,059 businesses on both sides: 4.58 to 1.11.",
         color=MUTED,fontsize=8.5)
fig.tight_layout(rect=[0,0.045,1,1])
out="assets/posts/restaurant-violations-are-bookkeeping/marin-break"
fig.savefig(out+".svg",format="svg",facecolor=SURFACE)
fig.savefig(out+".png",dpi=170,facecolor=SURFACE)
fig.savefig("assets/posts/restaurant-violations-are-bookkeeping/thumbnail.png",dpi=110,facecolor=SURFACE)
print("wrote",out+".svg/.png + thumbnail.png")
