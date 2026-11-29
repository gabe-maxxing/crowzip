import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"serif","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,"axes.edgecolor":"#999","xtick.color":"#666","ytick.color":"#191919"})
BLUE,ORANGE,AQUA="#257de0","#f47230","#00b894"; GREY="#b8b8b8"
d=[("LLMLingua-2 (rate 0.33)",-64.2,ORANGE),("LLMLingua-2 (rate 0.5)",-46.7,ORANGE),("crow code (full)",-12.3,BLUE),("Codebook only",-7.9,AQUA),("Filler drop only",-3.7,AQUA),("Schema only",-0.6,GREY),("JSON envelope",57.9,GREY),("gzip + base64",248.7,GREY)][::-1]
fig,ax=plt.subplots(figsize=(6.2,2.9))
for i,(n,v,c) in enumerate(d):
    x=min(v,80); ax.barh(i,x,color=c,height=0.62)
    lab=f"{v:+.1f}%"+(" (bar cut)" if v>80 else "")
    ax.text(3 if v<0 else x+2,i,lab,va="center",ha="left",fontsize=8,color="#191919")
ci=[n for n,_,_ in d].index("crow code (full)")
ax.errorbar([-12.3],[ci],xerr=[[3.3],[3.6]],fmt="none",ecolor="#191919",capsize=3,lw=1)
ax.set_yticks(range(len(d))); ax.set_yticklabels([n for n,_,_ in d]); ax.tick_params(axis="y",length=0)
ax.axvline(0,color="#191919",lw=0.8); ax.set_xlim(-70,130)
ax.set_xlabel("Change in total tokens vs. original English (%)")
ax.grid(axis="x",color="#eee"); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("tokens.pdf")
