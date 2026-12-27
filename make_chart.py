"""Draw marin-break.svg and .png for the post. Run from the site's root folder.

Left: the yearly series as published in the post. Right: the monthly series from
`reproduce.py listing`, taken 2026-12-27."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

SURFACE="#fcfcfb"; INK="#0b0b0b"; INK2="#52514e"; BLUE="#2a78d6"; MUTED="#9a9994"

years=list(range(2014,2026))
vals=[4.08,3.73,4.97,5.02,3.63,1.42,1.21,0.74,0.95,0.93,1.01,1.07]
# January 2018 to March 2020
monthly=[4.14,5.56,5.12,4.44,3.98,4.30,5.76,5.24,5.52,2.60,1.02,1.08,
         0.98,0.91,1.18,0.97,1.04,0.82,0.97,0.93,0.97,2.82,3.84,2.62,
         0.90,0.97,0.97]

fig,(ax1,ax2)=plt.subplots(1,2,figsize=(11,4.4),facecolor=SURFACE)
for ax in (ax1,ax2):
    ax.set_facecolor(SURFACE)
    for s in ("top","right"): ax.spines[s].set_visible(False)
    for s in ("left","bottom"):
        ax.spines[s].set_color("#d8d7d2"); ax.spines[s].set_linewidth(1)
    ax.tick_params(colors=INK2,labelsize=9,length=0)
    ax.grid(axis="y",color="#e8e7e2",linewidth=1,zorder=1)
    ax.set_axisbelow(True)
    ax.set_ylim(0,6.4)
    ax.yaxis.set_major_locator(MultipleLocator(1))

# --- panel 1: the year series
ax1.axvspan(2018.5,2025.5,color="#eef2f6",zorder=0)
ax1.plot(years,vals,color=BLUE,linewidth=2,marker="o",markersize=5.5,
         markerfacecolor=BLUE,markeredgecolor=SURFACE,markeredgewidth=1.5,zorder=3)
ax1.annotate("4.30 average",xy=(2016.1,5.5),color=INK,fontsize=9.5,ha="center")
ax1.annotate("1.11 average",xy=(2022.0,1.75),color=INK,fontsize=9.5,ha="center")
ax1.set_xlim(2013.4,2025.6)
ax1.set_xticks([2014,2016,2018,2020,2022,2024])
ax1.set_title("Violations listed per routine inspection, by year",
              color=INK,fontsize=11.5,loc="left",pad=12)

# --- panel 2: the months around the change
x=list(range(len(monthly)))
ax2.axvspan(9.5,x[-1]+.5,color="#eef2f6",zorder=0)
ax2.plot(x,monthly,color=BLUE,linewidth=2,marker="o",markersize=5.5,
         markerfacecolor=BLUE,markeredgecolor=SURFACE,markeredgewidth=1.5,zorder=3)
ax2.annotate("October 2018",xy=(9.35,2.6),ha="left",va="center",color=INK,fontsize=9.5,
             xytext=(10.1,3.0))
ax2.annotate("October to\nDecember 2019",xy=(22,3.84),xytext=(22,4.25),ha="center",va="bottom",
             color=INK,fontsize=9.5,linespacing=1.4)
ax2.set_xlim(-.6,x[-1]+.6)
ax2.set_xticks([0,6,12,18,24])
ax2.set_xticklabels(["Jan 2018","Jul 2018","Jan 2019","Jul 2019","Jan 2020"])
ax2.set_title("The same count by month, 2018 to early 2020",
              color=INK,fontsize=11.5,loc="left",pad=12)

fig.text(0.008,0.015,"Routine inspections only, Marin County CA. Shading: after the public file changed.",
         color=MUTED,fontsize=8.5)
fig.tight_layout(rect=[0,0.045,1,1],w_pad=3)
out="assets/posts/restaurant-violations-are-bookkeeping/marin-break"
fig.savefig(out+".svg",format="svg",facecolor=SURFACE)
fig.savefig(out+".png",dpi=170,facecolor=SURFACE)
print("wrote",out+".svg/.png")
