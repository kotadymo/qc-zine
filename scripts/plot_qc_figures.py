"""Generate reproducible core QC teaching charts (not article-ready Japanese labels).
Python 3.10+, numpy and matplotlib. Use --out to select output folder.
"""
import argparse
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from validate_datasets import read, validate

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out", default="build/qc-figures")
    out=Path(p.parse_args().out)
    out.mkdir(parents=True,exist_ok=True)
    validate()
    def save(fig,name):
        fig.tight_layout()
        fig.savefig(out/(name+".png"),dpi=160,bbox_inches="tight")
        plt.close(fig)
    rows=[r for r in read("items") if r["phase"]=="baseline"]
    # Pareto: counts, not nonconforming units.
    keys=["underweight","overweight","crack","deformation","packaging"]
    values=sorted([(k,sum(int(r[k]) for r in rows)) for k in keys],key=lambda x:-x[1])
    names,counts=zip(*values)
    fig,ax=plt.subplots()
    ax.bar(names,counts);ax.set_ylabel("Defect occurrences");ax.tick_params(axis="x",rotation=20)
    ax2=ax.twinx();ax2.plot(names,np.cumsum(counts)/sum(counts)*100,marker="o");ax2.set_ylim(0,105);ax2.set_ylabel("Cumulative %")
    save(fig,"009-pareto")
    fig,ax=plt.subplots()
    ax.hist([float(r["weight_g"]) for r in rows],bins=np.arange(95,104.5,.5),edgecolor="white")
    for x in (98,102):ax.axvline(x,linestyle="--",label=f"Spec {x} g")
    ax.set(xlabel="Weight (g)",ylabel="Frequency");ax.legend();save(fig,"012-histogram")
    # Phase I limits, fixed for monitor; n=5 constants.
    rr=read("spc_weights")
    def groups(phase):
        return np.array([[float(r["weight_g"]) for r in rr if r["phase"]==phase and int(r["group"])==g] for g in range(1,26)])
    ref,mon=groups("reference"),groups("monitor")
    xbar=ref.mean(axis=1).mean();rbar=np.ptp(ref,axis=1).mean();sbar=ref.std(axis=1,ddof=1).mean()
    def chart(y,cl,lcl,ucl,name,ylabel,start=1):
        order = np.arange(start, start+len(y))
        fig,ax=plt.subplots();ax.plot(order,y,marker="o")
        for v,label,ls in [(cl,"CL","-"),(lcl,"LCL","--"),(ucl,"UCL","--")]:
            ax.plot(order,np.broadcast_to(v,len(y)),ls,label=label)
        ax.set(xlabel="Sample order",ylabel=ylabel);ax.legend();save(fig,name)
    chart(mon.mean(axis=1),xbar,xbar-.577*rbar,xbar+.577*rbar,"037-xbar-r-mean","Group mean (g)")
    chart(np.ptp(mon,axis=1),rbar,0,2.114*rbar,"037-r","Range (g)")
    chart(mon.mean(axis=1),xbar,xbar-1.427*sbar,xbar+1.427*sbar,"037-xbar-s-mean","Group mean (g)")
    chart(mon.std(axis=1,ddof=1),sbar,0,2.089*sbar,"037-s","Sample SD (g)")
    x=np.array([float(r["weight_g"]) for r in read("spc_individual")])
    # First 25 observations define reference; all points displayed.
    cl=x[:25].mean();mrbar=np.abs(np.diff(x[:25])).mean()
    chart(x,cl,cl-2.66*mrbar,cl+2.66*mrbar,"038-individual","Weight (g)")
    chart(np.abs(np.diff(x)),mrbar,0,3.267*mrbar,"038-moving-range","Moving range (g)",start=2)
    for mode in ("fixed","variable"):
        r=[r for r in read("spc_counts") if r["mode"]==mode]
        n=np.array([int(z["inspected"]) for z in r]);k=np.array([int(z["nonconforming"]) for z in r]);c=np.array([int(z["defect_count"]) for z in r])
        ph=k.sum()/n.sum();uh=c.sum()/n.sum()
        if mode=="variable":
            d=3*np.sqrt(ph*(1-ph)/n);chart(k/n,ph,np.maximum(0,ph-d),np.minimum(1,ph+d),"039-p","Nonconforming proportion")
            d=3*np.sqrt(uh/n);chart(c/n,uh,np.maximum(0,uh-d),uh+d,"040-u","Defects per unit")
        else:
            cl=n[0]*ph;d=3*np.sqrt(n[0]*ph*(1-ph));chart(k,cl,max(0,cl-d),min(n[0],cl+d),"039-np","Nonconforming units")
            cl=c.mean();d=3*np.sqrt(cl);chart(c,cl,max(0,cl-d),cl+d,"040-c","Defects")
    # Illustrative binomial OC for independent Bernoulli sampling, n=50,c=2.
    prob=np.linspace(0,.2,201);accept=sum(math.comb(50,k)*prob**k*(1-prob)**(50-k) for k in range(3))
    fig,ax=plt.subplots();ax.plot(prob,accept);ax.set(xlabel="Nonconforming probability",ylabel="Acceptance probability");save(fig,"044-oc")
    r=read("regression");x=np.array([float(z["temperature_index"]) for z in r]);y=np.array([float(z["quality_score"]) for z in r]);b,a=np.polyfit(x,y,1)
    fig,ax=plt.subplots();ax.scatter(x,y);xx=np.sort(x);ax.plot(xx,a+b*xx);ax.set(xlabel="Fictional condition index",ylabel="Quality score");save(fig,"051-regression")
    fig,ax=plt.subplots();ax.scatter(a+b*x,y-a-b*x);ax.axhline(0);ax.set(xlabel="Fitted value",ylabel="Residual");save(fig,"052-residual")
    d=read("doe");fig,ax=plt.subplots()
    for m in ("M1","M2"):
        ax.plot(["L","M","H"],[np.mean([float(z["quality_score"]) for z in d if z["material"]==m and z["condition"]==c]) for c in ("L","M","H")],marker="o",label=m)
    ax.set(xlabel="Condition",ylabel="Mean quality score");ax.legend();save(fig,"055-interaction")
    print("Charts saved to",out)
if __name__=="__main__":
    main()
