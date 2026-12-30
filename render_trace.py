"""Draw a clean, disclosure-labelled illustration of the saved actual ADK trace."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT=Path(__file__).resolve().parent
trace=json.loads((ROOT/"reports/adk_trace.json").read_text())
fig=plt.figure(figsize=(12,7),facecolor="#f3f6fa")
ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,12);ax.set_ylim(0,7);ax.axis("off")
blue="#162939"; muted="#507184"; teal="#087f73"
ax.text(.5,6.58,"EvidenceDesk | ADK execution trace",fontsize=25,weight="bold",color=blue)
ax.text(.5,6.12,"ACTUAL OFFLINE RUN  /  FICTIONAL COMMUNITY HUB  /  NO MODEL OR API KEY",fontsize=11,weight="bold",color=muted)
names=["Evidence search","Critic","Reviser"]
counts={s:sum(r["status"]==s for r in trace["findings"]) for s in ("supported","contradicted","conflicting","unknown")}
details=[f"{len(trace['findings'])} claims • {sum(len(r['evidence']) for r in trace['findings'])} source matches",
         f"{counts['supported']} supported • {counts['contradicted']} contradicted\n{counts['conflicting']} conflict • {counts['unknown']} unknown","Evidence-led revision\nNo invented sources"]
for i,(n,d,e) in enumerate(zip(names,details,trace["events"])):
 x=.5+i*3.75
 ax.add_patch(FancyBboxPatch((x,4.07),3.25,1.54,boxstyle="round,pad=.12,rounding_size=.14",fc="white",ec="#c9d6e1",lw=1.5))
 ax.text(x+.22,5.25,"0"+str(i+1)+"  "+n,fontsize=13,weight="bold",color=teal)
 ax.text(x+.22,4.72,d,fontsize=10.3,color=blue,linespacing=1.5)
 ax.text(x+.22,4.25,e["agent"],fontsize=9,color=muted,family="monospace")
 if i<2:ax.add_patch(FancyArrowPatch((x+3.32,4.8),(x+3.72,4.8),arrowstyle="-|>",mutation_scale=14,color=muted))
ax.text(.5,3.58,"Claim ledger" + (" (first 6)" if len(trace["findings"])>6 else ""),fontsize=14,weight="bold",color=blue)
colors={"supported":"#087f73","contradicted":"#a33a32","conflicting":"#986214","unknown":"#53697b"}
rows=trace["findings"][:6]
for i,r in enumerate(rows):
 y=3.12-i*.38; label=r["field"].replace("_"," "); verdict=r["status"].upper()
 ax.text(.5,y,label,fontsize=10.6,color=blue)
 ax.text(3.26,y,r["claimed"],fontsize=10.6,color=muted)
 ax.text(6.1,y,verdict,fontsize=10,weight="bold",color=colors[r["status"]])
 ids=", ".join(e["source_id"] for e in r["evidence"]) or "No matching record"
 ax.text(8.8,y,ids,fontsize=10.2,color=blue)
 ax.plot([.5,11.5],[y-.15,y-.15],lw=.5,color="#d8e1e9")
ax.text(.5,.42,"Rendered from reports/adk_trace.json • deterministic fixture, not a live Gemini response",fontsize=11,color=muted)
fig.savefig(ROOT/"reports/execution_trace.png",dpi=120,bbox_inches="tight",pad_inches=.12)
