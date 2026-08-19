import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"]="Arial"
W,H=1200,800; DPI=100
INK="#0b0b0b"; GRAY="#6b6a66"; BLUE="#2a78d6"; RULE="#e3e2dd"; BG="#ffffff"

years=list(range(2014,2026))
vals=[4.08,3.73,4.97,5.02,3.63,1.42,1.21,0.74,0.95,0.93,1.01,1.07]

fig=plt.figure(figsize=(W/DPI,H/DPI),dpi=DPI,facecolor=BG)
fig.text(0.063,0.925,"Marin County Restaurant Inspections",fontsize=34,weight="bold",color=INK,va="top")
fig.text(0.063,0.852,"violations written down per routine visit",fontsize=21,color=GRAY,va="top")

ax=fig.add_axes([0.063,0.375,0.874,0.40]); ax.set_facecolor(BG)
for s in ax.spines.values(): s.set_visible(False)
ax.plot(years,vals,color=BLUE,linewidth=5,solid_capstyle="round",zorder=3)
ax.plot(years,vals,"o",color=BLUE,markersize=9,markeredgecolor=BG,markeredgewidth=2.5,zorder=4)
ax.set_ylim(-0.5,7.4); ax.set_xlim(2013.5,2025.5)
ax.set_yticks([]); ax.set_xticks([])

ax.annotate("4.3",xy=(2015.4,6.35),fontsize=34,weight="bold",color=INK,ha="center")
ax.annotate("a visit through 2018",xy=(2015.4,5.55),fontsize=16,color=GRAY,ha="center")
ax.annotate("1.1",xy=(2022.3,2.75),fontsize=34,weight="bold",color=INK,ha="center")
ax.annotate("a visit from 2019 on",xy=(2022.3,1.95),fontsize=16,color=GRAY,ha="center")

fig.add_artist(plt.Line2D([0.063,0.937],[0.305,0.305],color=RULE,linewidth=2))
fig.text(0.063,0.258,"S A M E   I N S P E C T O R S ,   S A M E   R E S T A U R A N T S",
         fontsize=15,weight="bold",color=BLUE,va="top")
fig.text(0.058,0.196,"74% fewer violations",fontsize=64,weight="bold",color=INK,va="top")

fig.savefig("assets/posts/restaurant-violations-are-bookkeeping/thumbnail.png",dpi=DPI,facecolor=BG)
print("ok")
