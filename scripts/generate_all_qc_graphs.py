"""Generate QC series publication PNGs and a mapping manifest.

Run from any directory. CSVs and posts are read relative to this script.
Statistical charts are recomputed; remaining original SVG figures are rendered.
No network, no article edits, no git push.
"""
import argparse
import csv
import html
from io import BytesIO
import re
from pathlib import Path
import warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import stats
from PIL import Image
import fitz
from validate_datasets import read, validate

ROOT = Path(__file__).resolve().parents[1]
BROWN, BLUE, GOLD, RED, GREEN = "#98704a", "#447fa8", "#c09b45", "#b74e48", "#28865b"
COLORS = [BROWN, BLUE, GREEN]
KEYS = ["crack", "packaging", "deformation", "underweight", "overweight"]
LABELS = ["割れ", "包装", "変形", "重量不足", "重量超過"]
URL = "https://raw.githubusercontent.com/kotadymo/blog-img/main/qc/graphs/"
REGISTRY = {}
def register(ep, idx, title, source):
    def deco(fn):
        key = (ep, idx)
        if key in REGISTRY:
            raise ValueError(f"Duplicate figure {key}")
        REGISTRY[key] = (title, source, fn)
        return fn
    return deco

def data(name, **filters):
    return [r for r in read(name) if all(r[k] == str(v) for k,v in filters.items())]
def arr(rows, key):
    return np.array([float(r[key]) for r in rows])
def num(name, key, **filters):
    return arr(data(name, **filters), key)
def figure(title, xlabel="", ylabel="", size=(8,4.8)):
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.grid(axis="y", alpha=.20)
    ax.set_axisbelow(True)
    return fig, ax
def note(fig, text):
    fig.supxlabel(text, fontsize=9, color="#555555")
def specs(ax):
    for i, x in enumerate((98,102)):
        ax.axvline(x, color=RED, ls="--", label="教材規格限界" if i==0 else None)
def counts(phase="baseline"):
    r=data("items",phase=phase)
    return np.array([sum(int(x[k]) for x in r) for k in KEYS])
def rates(phase):
    return np.array([num("items","nonconforming",phase=phase,line=l).mean()*100 for l in "ABC"])
def bars(ax, names, a, b, labels=("改善前","改善後")):
    x=np.arange(len(names))
    for v, off, color, label in [(a,-.19,BROWN,labels[0]),(b,.19,BLUE,labels[1])]:
        rect=ax.bar(x+off,v,.36,color=color,label=label)
        ax.bar_label(rect,fmt="%.1f",padding=3,fontsize=9)
    ax.set_xticks(x,names)
    ax.margins(y=.18)
    ax.legend()
def pareto():
    fig,ax=figure("改善前の不適合分類別パレート図","不適合分類","不適合件数（件）")
    c=counts(); order=np.argsort(-c); c=c[order]; names=np.array(LABELS)[order]
    x=np.arange(len(c)); rect=ax.bar(x,c,color=BROWN)
    ax.bar_label(rect,padding=3); ax.set_xticks(x,names)
    ax.set_ylim(0,80)
    ax2=ax.twinx(); ax2.plot(x,np.cumsum(c)/c.sum()*100,"o-",color=GOLD)
    ax2.set(ylabel="累積比率（%）",ylim=(0,100))
    note(fig,"600個・151件。複数分類を含む。")
    return fig
register(9,1,"パレート図","items.csv")(pareto)
register(64,1,"パレート図","items.csv")(pareto)

def reg_data():
    r=data("regression")
    return r,arr(r,"temperature_index"),arr(r,"quality_score")
def scatter(fit=False, stratified=False):
    r,x,y=reg_data()
    fig,ax=figure("温度指標と品質スコア","温度指標（架空）","品質スコア")
    if stratified:
        for l,c in zip("ABC",COLORS):
            mask=np.array([z["line"]==l for z in r])
            ax.scatter(x[mask],y[mask],label=l+"ライン",color=c)
    else:
        ax.scatter(x,y,color=BROWN)
    if fit:
        b,a=np.polyfit(x,y,1); xx=np.linspace(x.min(),x.max(),100)
        ax.plot(xx,a+b*xx,color="#333333",label="最小二乗回帰直線")
    if fit or stratified: ax.legend()
    note(fig,"観測データ30点。因果関係を示すものではない。")
    return fig
register(10,1,"散布図","regression.csv")(lambda:scatter())
register(50,1,"ライン別散布図","regression.csv")(lambda:scatter(stratified=True))
register(51,1,"回帰直線","regression.csv")(lambda:scatter(True,True))
register(67,1,"回帰直線","regression.csv")(lambda:scatter(True))

@register(12,1,"全体ヒストグラム","items.csv")
def hist_all():
    fig,ax=figure("改善前の重量分布","重量（g）","度数（個）")
    ax.hist(num("items","weight_g",phase="baseline"),bins=np.arange(96.5,103.01,.5),color=BROWN,edgecolor="white")
    specs(ax);ax.legend();return fig
@register(12,2,"ライン別ヒストグラム","items.csv")
def hist_lines():
    fig,axes=plt.subplots(3,1,figsize=(8,8),sharex=True,sharey=True,layout="constrained")
    for ax,l,c in zip(axes,"ABC",COLORS):
        ax.hist(num("items","weight_g",phase="baseline",line=l),bins=np.arange(96.5,103.01,.5),color=c,edgecolor="white")
        specs(ax);ax.set(title=l+"ライン（200個）",ylabel="度数（個）",ylim=(0,60));ax.grid(axis="y",alpha=.2)
    axes[-1].set_xlabel("重量（g）");return fig
@register(13,1,"日別不適合品数","items.csv")
def daily():
    y=np.array([num("items","nonconforming",phase="baseline",day=d).sum() for d in range(1,21)])
    fig,ax=figure("改善前の日別不適合品数","日","不適合品数（個）")
    ax.plot(range(1,21),y,"o-",color=BROWN);ax.axhline(y.mean(),ls="--",color=BLUE,label="平均（管理限界ではない）")
    ax.legend();return fig
@register(13,2,"ライン別比較・構成","items.csv")
def comparison():
    fig,axes=plt.subplots(1,2,figsize=(9,4.5),layout="constrained")
    line_rates=rates("baseline")
    rect=axes[0].bar(list("ABC"),line_rates,color=COLORS)
    axes[0].bar_label(rect,fmt="%.1f%%")
    axes[0].set(title="ライン別不適合品率",ylabel="不適合品率（%）",ylim=(0,40))
    defect_counts=counts("baseline")
    axes[1].pie(defect_counts,labels=LABELS,colors=COLORS,autopct="%1.1f%%")
    axes[1].set_title(f"不適合{defect_counts.sum()}件の種類別構成")
    return fig
@register(22,1,"平均が同じ標本の分布","独立教材例")
def desc():
    fig,ax=figure("平均100gでもばらつきは異なる","重量（g）","標本")
    for i,v in enumerate(([99,100,100,100,101],[97,99,100,101,103])):
        for x in sorted(set(v)):
            k=v.count(x)
            ax.scatter([x]*k,i+np.arange(k)*.09,color=COLORS[i])
    ax.set_yticks([0,1],["甲","乙"]);ax.axvline(100,ls="--",color="#777");ax.set_ylim(-.3,1.5);return fig
@register(24,1,"正規分布の規格外領域","理論 N(100,1)")
def normal():
    fig,ax=figure("正規分布と重量規格外の領域","重量（g）","確率密度")
    x=np.linspace(95,105,1201);y=stats.norm.pdf(x,100,1)
    ax.plot(x,y,color=BROWN);ax.fill_between(x,y,where=(x<98)|(x>102),color=RED,alpha=.6);specs(ax)
    ax.legend();note(fig,"理論例：規格外確率 約4.55%");return fig
@register(25,1,"二項・ポアソン分布","理論 B(10,0.1), Poisson(1)")
def discrete():
    fig,ax=figure("期待値1の二つの離散分布","不適合数","確率")
    k=np.arange(7);bars(ax,k,stats.binom.pmf(k,10,.1),stats.poisson.pmf(k,1),("二項分布","ポアソン分布"))
    # probability labels need more precision than ordinary bar labels
    for container in ax.containers:
        for annotation in list(ax.texts): annotation.remove()
        break
    for container in ax.containers: ax.bar_label(container,fmt="%.3f",fontsize=8,padding=2)
    note(fig,"7以上の確率は省略。");return fig
@register(26,1,"標本平均の理論分布","理論 B(n,0.5)/n")
def clt():
    fig,axes=plt.subplots(3,1,figsize=(8,7),sharex=True,layout="constrained")
    for ax,n in zip(axes,[1,4,25]):
        k=np.arange(n+1);ax.bar(k/n,stats.binom.pmf(k,n,.5),width=min(.07,.8/n),color=BROWN)
        ax.set(title=f"n = {n}",ylabel="確率",ylim=(0,.55))
    axes[-1].set_xlabel("標本平均（不適合品率）");return fig
@register(27,1,"標本分布の比較","理論分布")
def distributions():
    fig,axes=plt.subplots(2,2,figsize=(9,6),layout="constrained")
    for ax,dist,lo,hi,label in [(axes[0,0],stats.norm(),-4,4,"標準正規分布"),(axes[0,1],stats.t(4),-5,5,"t分布（自由度4）"),(axes[1,0],stats.chi2(4),0,18,"χ²分布（自由度4）"),(axes[1,1],stats.f(5,7),0,7,"F分布（自由度5,7）")]:
        x=np.linspace(lo,hi,600);ax.plot(x,dist.pdf(x),color=BROWN);ax.set(title=label,ylabel="確率密度")
    return fig
@register(28,1,"標本数と標準誤差","理論 σ=1g")
def standard_error():
    fig,ax=figure("標本数と標本平均の標準誤差","標本数 n","標準誤差（g）")
    n=np.arange(1,101);ax.plot(n,1/np.sqrt(n),color=BROWN)
    for i in (1,4,25,100):ax.scatter(i,1/np.sqrt(i),color=BLUE)
    note(fig,"独立同分布、母標準偏差1gの理論例。");return fig
@register(29,1,"反復信頼区間","固定シードの独立シミュレーション")
def intervals():
    rng=np.random.default_rng(20261210);x=rng.normal(100,1,(25,24));m=x.mean(axis=1);half=stats.t.ppf(.975,23)*x.std(axis=1,ddof=1)/np.sqrt(24)
    fig,ax=figure("反復標本の95%信頼区間","母平均の推定区間（g）","反復番号",size=(8,7))
    for i,(v,w) in enumerate(zip(m,half),1):
        ax.errorbar(v,i,xerr=w,fmt="o",color=BROWN if v-w<=100<=v+w else RED,capsize=2)
    ax.axvline(100,ls="--",color=BLUE,label="仮定した母平均");ax.legend()
    note(fig,"独立な正規標本のシミュレーション（固定seed）。");return fig

def reject(dist, lo, hi, observed, title, xlabel, two=True):
    fig,ax=figure(title,xlabel,"確率密度")
    x=np.linspace(lo,hi,1600);y=dist.pdf(x)
    a=dist.ppf(.025) if two else -np.inf; b=dist.ppf(.975 if two else .95)
    ax.plot(x,y,color=BROWN);ax.fill_between(x,y,where=(x<=a)|(x>=b),color=RED,alpha=.35,label="棄却域")
    for v in (a,b):
        if np.isfinite(v):ax.axvline(v,color=RED,ls="--")
    ax.axvline(observed,color=BLUE,label=f"観測統計量 {observed:.3f}")
    ax.legend();return fig
@register(30,1,"t検定棄却域","test_weights.csv: mean")
def ttest():
    w=num("test_weights","weight_g",group="mean");z=(w.mean()-100)/(w.std(ddof=1)/np.sqrt(len(w)))
    return reject(stats.t(len(w)-1),-5,5,z,"両側5%のt検定","t統計量")
@register(31,1,"母分散検定棄却域","test_weights.csv: variance")
def variance():
    w=num("test_weights","weight_g",group="variance");df=len(w)-1;z=df*w.var(ddof=1)/.8**2
    return reject(stats.chi2(df),0,60,z,"母分散の両側5%検定","χ²統計量")
@register(33,1,"F検定棄却域","test_weights.csv: ind_A/ind_B")
def ftest():
    a=num("test_weights","weight_g",group="ind_A");b=num("test_weights","weight_g",group="ind_B");z=a.var(ddof=1)/b.var(ddof=1)
    return reject(stats.f(len(a)-1,len(b)-1),0,4,z,"分散比の両側5%検定","F統計量")
@register(35,1,"独立性検定棄却域","test_contingency.csv")
def independence():
    r=data("test_contingency");z=stats.chi2_contingency([[int(v["packaging_ok"]),int(v["packaging_ng"])] for v in r],correction=False).statistic
    fig=reject(stats.chi2(1),.05,10,z,"独立性の検定（上側5%）","χ²統計量",False)
    note(fig,"原点近傍の密度は表示範囲外。");return fig

def groups(phase):
    return np.array([num("spc_weights","weight_g",phase=phase,group=g) for g in range(1,26)])
def limits():
    ref=groups("reference");return ref.mean(),np.ptp(ref,axis=1).mean(),ref.std(axis=1,ddof=1).mean()
def control(y,cl,lcl,ucl,title,ylabel,x=None,split=None,highlight_x=None):
    y=np.asarray(y);x=np.arange(1,len(y)+1) if x is None else np.asarray(x)
    fig,ax=figure(title,"観測順／群番号",ylabel)
    ax.plot(x,y,"o-",color=BROWN,ms=3)
    for v,name,col,ls in [(cl,"CL","#777777","-"),(lcl,"LCL",RED,"--"),(ucl,"UCL",RED,"--")]:
        ax.plot(x,np.broadcast_to(v,len(y)),color=col,ls=ls,label=name)
    bad=(y<lcl)|(y>ucl);ax.scatter(x[bad],y[bad],color=RED,zorder=5,label="限界超過" if bad.any() else None)
    if highlight_x is not None:
        selected=np.isin(x,highlight_x)
        within=selected & ~bad
        if within.any():
            ax.scatter(x[within],y[within],color=BLUE,zorder=6,label="第28点（限界内）")
    if split is not None:ax.axvline(split,color=BLUE,ls=":",label="基準期間の終了")
    fig.legend(loc="outside lower center", ncol=3)
    return fig
def spc(kind):
    m,r,s=limits();v=groups("monitor")
    if kind=="r":return control(np.ptp(v,axis=1),r,0,2.114*r,"R管理図","範囲（g）")
    if kind=="xr":return control(v.mean(axis=1),m,m-.577*r,m+.577*r,"X̄管理図（R方式）","群平均（g）")
    if kind=="s":return control(v.std(axis=1,ddof=1),s,0,2.089*s,"s管理図","標準偏差（g）")
    return control(v.mean(axis=1),m,m-1.427*s,m+1.427*s,"X̄管理図（s方式）","群平均（g）")
register(36,1,"群平均管理図","spc_weights.csv")(lambda:spc("xr"))
for idx,k in enumerate(("r","xr","s","xs"),1):
    register(37,idx,k+"管理図","spc_weights.csv")(lambda k=k:spc(k))
@register(38,1,"MR管理図","spc_individual.csv")
def mr():
    w=num("spc_individual","weight_g");r=np.abs(np.diff(w));cl=r[:24].mean()
    return control(r,cl,0,3.267*cl,"MR管理図（基準：最初の25点）","移動範囲（g）",np.arange(2,len(w)+1),25.5,highlight_x=[28])
@register(38,2,"X管理図","spc_individual.csv")
def individual():
    w=num("spc_individual","weight_g");cl=w[:25].mean();mr=np.abs(np.diff(w[:25])).mean()
    return control(w,cl,cl-2.66*mr,cl+2.66*mr,"X管理図（基準：最初の25点）","重量（g）",split=25.5,highlight_x=[28])
def count_control(kind):
    mode="variable" if kind in ("p","u") else "fixed"
    r=data("spc_counts",mode=mode);n=arr(r,"inspected");k=arr(r,"nonconforming");c=arr(r,"defect_count")
    p=k.sum()/n.sum();u=c.sum()/n.sum()
    if kind=="p":
        d=3*np.sqrt(p*(1-p)/n);return control(k/n,p,np.maximum(0,p-d),np.minimum(1,p+d),"p管理図","不適合品率")
    if kind=="np":
        cl=n[0]*p;d=3*np.sqrt(n[0]*p*(1-p));return control(k,cl,max(0,cl-d),min(n[0],cl+d),"np管理図","不適合品数（個）")
    if kind=="c":
        cl=c.mean();d=3*np.sqrt(cl);return control(c,cl,max(0,cl-d),cl+d,"c管理図（ポアソン近似）","不適合件数")
    d=3*np.sqrt(u/n);return control(c/n,u,np.maximum(0,u-d),u+d,"u管理図（ポアソン近似）","件数/個")
for ep,ks in [(39,("p","np")),(40,("c","u"))]:
    for idx,k in enumerate(ks,1):register(ep,idx,k+"管理図","spc_counts.csv")(lambda k=k:count_control(k))
@register(41,1,"工程能力と規格の比較","独立正規モデル例")
def capability():
    fig,ax=figure("同じ規格幅と異なる工程分布","重量（g）","確率密度")
    x=np.linspace(96,104,600)
    for m,s,c in [(100,2/3,BROWN),(100.5,.5,BLUE)]:
        ax.plot(x,stats.norm.pdf(x,m,s),color=c,label=f"平均 {m}g、σ={s:.3f}g")
    specs(ax);ax.legend();return fig
def phases(kind, candidate=False):
    m,r,_=limits()
    fig,axes=plt.subplots(3,1,figsize=(9,8),sharex=True,sharey=True,layout="constrained")
    for ax,phase,title in zip(axes,("reference","monitor","post_trial"),("基準期間","監視期間","改善試行後")):
        g=groups(phase);y=g.mean(axis=1) if kind=="x" else np.ptp(g,axis=1)
        cl,lo,hi=(m,m-.577*r,m+.577*r) if kind=="x" else (r,0,2.114*r)
        x=np.arange(1,26);ax.plot(x,y,"o-",ms=3,color=BROWN)
        for v,col,ls in [(cl,"#777777","-"),(lo,RED,"--"),(hi,RED,"--")]:ax.axhline(v,color=col,ls=ls)
        bad=(y<lo)|(y>hi);ax.scatter(x[bad],y[bad],color=RED,zorder=4)
        if candidate and phase=="post_trial":
            pm=g.mean();pr=np.ptp(g,axis=1).mean()
            for v in (pm-.577*pr,pm+.577*pr):ax.axhline(v,color=BLUE,ls=":",label="候補限界（未承認）" if v<pm else None)
            ax.legend()
        ax.set(title=title,ylabel="群平均（g）" if kind=="x" else "範囲（g）");ax.grid(alpha=.15)
    axes[-1].set_xlabel("各期間の群番号")
    note(fig,"赤破線：基準期間の管理限界。");return fig
register(42,1,"三期間の群平均","spc_weights.csv")(lambda:phases("x",True))
register(66,1,"三期間のX̄管理図","spc_weights.csv")(lambda:phases("x"))
register(66,2,"三期間のR管理図","spc_weights.csv")(lambda:phases("r"))
@register(44,1,"OC曲線","二項モデル n=50/100,c=2")
def oc():
    fig,ax=figure("計数抜取検査のOC曲線","母不適合品率（%）","ロット合格確率（%）")
    p=np.linspace(0,.2,501)
    for n,c in [(50,BROWN),(100,BLUE)]:ax.plot(100*p,100*stats.binom.cdf(2,n,p),color=c,label=f"n={n}, c=2")
    ax.legend();return fig
@register(45,1,"片側下限の判定例","inspection.csv")
def variable_sampling():
    w=num("inspection","weight_g");m=w.mean();s=w.std(ddof=1);x=np.linspace(96,104,600)
    fig,ax=figure("標本平均と標準偏差による片側判定例","重量（g）","モデル密度")
    ax.plot(x,stats.norm.pdf(x,m,s),color=BROWN)
    for v,c,label in [(98,RED,"下限規格"),(m-2*s,BLUE,"標本平均−2s"),(m,"#777777","標本平均")]:ax.axvline(v,color=c,ls="--",label=label)
    ax.legend();note(fig,"正規モデルの概念図。正式な検査方式ではない。");return fig
@register(46,1,"測定器別平均誤差","measurement.csv")
def measurement():
    fig,ax=figure("参照値別の平均測定誤差","参照値（g）","平均誤差（g）")
    for gauge,c in zip("AB",COLORS):
        rr=data("measurement",gauge=gauge);refs=sorted(set(arr(rr,"reference_g")))
        errs=[np.mean([float(r["observed_g"])-v for r in rr if float(r["reference_g"])==v]) for v in refs]
        ax.plot(refs,errs,"o-",color=c,label="はかり"+gauge)
    ax.axhline(0,color="#777",ls="--");ax.legend();return fig
@register(50,2,"観測順推移","regression.csv")
def time_reg():
    r,x,y=reg_data();days=arr(r,"day");fig,axes=plt.subplots(2,1,figsize=(8,6),sharex=True,layout="constrained")
    axes[0].plot(days,x,"o-",color=BROWN);axes[0].set_ylabel("温度指標（架空）")
    axes[1].plot(days,y,"o-",color=BLUE);axes[1].set(ylabel="品質スコア",xlabel="日")
    note(fig,"日ごとにラインが交替する独立教材データ。");return fig
def residual(time=False):
    r,x,y=reg_data();b,a=np.polyfit(x,y,1);fit=a+b*x
    fig,ax=figure("残差図","日" if time else "当てはめ値","残差")
    ax.scatter(arr(r,"day") if time else fit,y-fit,color=BROWN);ax.axhline(0,color="#777",ls="--");return fig
register(52,1,"当てはめ値と残差","regression.csv")(lambda:residual())
register(52,2,"時間順残差","regression.csv")(lambda:residual(True))
@register(53,1,"試作の実施順","doe.csv")
def run_order():
    fig,ax=figure("試作条件の無作為化された実施順","実施順","工程条件")
    for m,c in zip(("M1","M2"),COLORS):
        r=data("doe",material=m);ax.scatter(arr(r,"run_order"),["LMH".index(v["condition"]) for v in r],color=c,label=m)
    ax.set_yticks([0,1,2],list("LMH"));ax.legend();return fig
def group_points(groups_,labels,title):
    fig,ax=figure(title,"条件","品質スコア")
    for i,v in enumerate(groups_):
        ax.scatter(i+np.linspace(-.10,.10,len(v)),v,color=COLORS[i%3],alpha=.8)
        ax.plot([i-.18,i+.18],[np.mean(v)]*2,color="#222222",lw=2)
    ax.set_xticks(range(len(labels)),labels);return fig
@register(54,1,"一元配置の観測値","doe.csv: M1")
def one_way():
    return group_points([num("doe","quality_score",material="M1",condition=k) for k in "LMH"],list("LMH"),"材料M1の一元配置実験")
def interaction():
    fig,ax=figure("材料と工程条件の交互作用","工程条件","平均品質スコア")
    for m,c in zip(("M1","M2"),COLORS):ax.plot(list("LMH"),[num("doe","quality_score",material=m,condition=k).mean() for k in "LMH"],"o-",color=c,label=m)
    ax.legend();return fig
register(55,1,"交互作用図","doe.csv")(interaction)
register(67,2,"交互作用図","doe.csv")(interaction)
@register(56,1,"確認実験の観測値","confirmation.csv")
def confirmation():
    return group_points([num("confirmation","quality_score",condition=k) for k in ("reference","candidate")],["基準条件","候補条件"],"独立確認実験")
register(67,3,"確認実験の観測値","confirmation.csv")(confirmation)
@register(59,1,"包装機MTBF・MTTR","reliability.csv")
def maintenance():
    fig,axes=plt.subplots(1,2,figsize=(8,4.5),layout="constrained")
    for ax,key,title in [(axes[0],"operating_h","MTBF"),(axes[1],"repair_h","MTTR")]:
        v=[num("reliability",key,phase=p,equipment="wrapper").mean() for p in ("baseline","final")]
        rect=ax.bar(["改善前","改善後"],v,color=[BROWN,BLUE]);ax.bar_label(rect,fmt="%.3f");ax.set(title=title,ylabel="時間（h）");ax.margins(y=.2)
    note(fig,"左右の尺度は別。完全観測8サイクルずつの記述集計。");return fig
@register(65,1,"品率差と件数差の区間","test_counts.csv, items.csv")
def differences():
    trial=data("test_counts");pairs=[[(int(r["inspected"]),int(r["nonconforming"]),int(r["defect_count"])) for r in trial],[(600,int(num("items","nonconforming",phase=p).sum()),int(num("items","defect_count",phase=p).sum())) for p in ("baseline","final")]]
    fig,axes=plt.subplots(2,1,figsize=(8,6),layout="constrained")
    for j,ax in enumerate(axes):
        for i,((n,x,c),(m,y,d)) in enumerate(pairs):
            p=x/n;q=y/m
            diff,se=(p-q,np.sqrt(p*(1-p)/n+q*(1-q)/m)) if j==0 else (c/n-d/m,np.sqrt(c/n**2+d/m**2))
            ax.errorbar(100*diff,i,xerr=196*se,fmt="o",capsize=5,color=COLORS[i])
        ax.set_yticks([0,1],["予備試験","最終改善"]);ax.axvline(0,color="#777",ls="--");ax.set_xlabel("品率差（ポイント）" if j==0 else "件数差（件/100個）")
        ax.set_title("95%近似信頼区間（前−後）")
    note(fig,"単純モデルの仮定による教材計算。独立性・因果効果は未確認。");return fig
@register(70,1,"ライン別改善前後","items.csv")
def final_rates():
    fig,ax=figure("ライン別の不適合品率","ライン","不適合品率（%）")
    bars(ax,list("ABC"),rates("baseline"),rates("final"));return fig
@register(70,2,"分類別改善前後","items.csv")
def final_counts():
    fig,ax=figure("分類別の不適合件数","分類","不適合件数（件）")
    bars(ax,LABELS,counts(),counts("final"));return fig
register(64,3,"ライン別改善前後","items.csv")(final_rates)

@register(34,1,"予備試験の品率・件数率","test_counts.csv")
def trial_counts():
    r=data("test_counts");n=arr(r,"inspected")
    fig,axes=plt.subplots(1,2,figsize=(8,4.5),layout="constrained")
    for ax,key,unit in [(axes[0],"nonconforming","不適合品率（%）"),(axes[1],"defect_count","件数/100個")]:
        v=100*arr(r,key)/n;rect=ax.bar(["予備試験前","予備試験後"],v,color=[BROWN,BLUE]);ax.bar_label(rect,fmt="%.2f");ax.set_ylabel(unit);ax.margins(y=.2)
    return fig

def get_font(path):
    if path:
        font_manager.fontManager.addfont(str(path))
        name=font_manager.FontProperties(fname=str(path)).get_name()
    else:
        names={f.name for f in font_manager.fontManager.ttflist}
        name=next((n for n in ("Noto Sans CJK JP","Noto Sans JP","IPAexGothic","Yu Gothic","Meiryo","MS Gothic","Hiragino Sans") if n in names),None)
        if name is None:
            raise SystemExit("日本語フォントが見つかりません。--font で日本語フォントのファイルを指定してください。")
    plt.rcParams.update({"font.family":name,"font.size":12,"axes.unicode_minus":False,"figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white"})
    return name

FIG_RE=re.compile(r"<figure\b[^>]*>.*?</figure>",re.S|re.I)
SVG_RE=re.compile(r"<svg\b[^>]*>.*?</svg>",re.S|re.I)
def caption(fragment):
    m=re.search(r"<figcaption\b[^>]*>(.*?)</figcaption>",fragment,re.S|re.I)
    return html.unescape(re.sub(r"<[^>]+>","",m.group(1))).strip() if m else ""
def render_svg(fragment, path, font, width):
    # PyMuPDF SVG renderer is portable on Windows. Text is explicitly assigned
    # to a Japanese font; convert text to paths with matplotlib TextPath.
    import xml.etree.ElementTree as ET
    from matplotlib.textpath import TextPath
    from matplotlib.transforms import Affine2D
    from matplotlib.path import Path as MPath
    from matplotlib.font_manager import FontProperties
    imgs=[]
    for raw in SVG_RE.findall(fragment):
        root=ET.fromstring(raw)
        ns="{http://www.w3.org/2000/svg}"
        def walk(parent, inherited):
            style={**inherited,**parent.attrib}
            for i,child in enumerate(list(parent)):
                if child.tag.split("}")[-1]!="text":
                    walk(child,style);continue
                a={**style,**child.attrib}
                if len(child):raise ValueError("Nested SVG text is not supported")
                label=child.text or ""
                if not label:continue
                size=float(a.get("font-size","12").replace("px",""))
                x=float(a.get("x","0"));y=float(a.get("y","0"))
                prop=FontProperties(family=font,weight=a.get("font-weight","normal"))
                tp=TextPath((0,0),label,size=size,prop=prop)
                bb=tp.get_extents()
                shift=0 if a.get("text-anchor") not in ("middle","end") else ((bb.x0+bb.x1)/2 if a["text-anchor"]=="middle" else bb.x1)
                tr=Affine2D().scale(1,-1).translate(x-shift,y)
                tp=tr.transform_path(tp)
                # iter_segments yields control points for Bézier curves.
                parts=[]
                for pts,code in tp.iter_segments(curves=True):
                    cmd={MPath.MOVETO:"M",MPath.LINETO:"L",MPath.CURVE3:"Q",MPath.CURVE4:"C",MPath.CLOSEPOLY:"Z"}[code]
                    parts.append(cmd+(" ".join(f"{v:.4f}" for v in pts) if cmd!="Z" else ""))
                el=ET.Element(ns+"path",{"d":" ".join(parts),"fill":a.get("fill","#333333"),"stroke":"none"})
                if "transform" in child.attrib:el.set("transform",child.attrib["transform"])
                parent.remove(child);parent.insert(i,el)
        walk(root,{})
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        raw=ET.tostring(root,encoding="utf-8")
        if any(element.tag == ns+"marker" for element in root.iter()):
            # MuPDF drops marker arrowheads, which encode direction in these diagrams.
            import resvg_py

            rendered = resvg_py.svg_to_bytes(
                svg_string=raw.decode("utf-8"), width=width, background="white",
                skip_system_fonts=True,
            )
            with Image.open(BytesIO(rendered)) as marker_image:
                imgs.append(marker_image.convert("RGB"))
        else:
            with fitz.open(stream=raw,filetype="svg") as doc:
                page=doc[0];scale=width/page.rect.width
                pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
                imgs.append(Image.frombytes("RGB",(pix.width,pix.height),pix.samples))
    if not imgs:raise ValueError("SVG not found")
    canvas=Image.new("RGB",(width,sum(im.height for im in imgs)+12*(len(imgs)-1)),"white")
    y=0
    for im in imgs:canvas.paste(im,(0,y));y+=im.height+12
    canvas.save(path)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"build"/"qc-graphs")
    parser.add_argument("--episode",type=int,nargs="+",help="Only selected episode numbers")
    parser.add_argument("--font",type=Path,help="Japanese font file, e.g. Noto Sans JP")
    parser.add_argument("--width",type=int,default=1200)
    parser.add_argument("--list",action="store_true",help="List registered figures without rendering")
    args=parser.parse_args()
    if args.width<600:parser.error("--width must be at least 600")
    posts=sorted((ROOT/"blog"/"posts").glob("[0-9][0-9][0-9]-*.html"))
    episodes=[int(p.name[:3]) for p in posts]
    if episodes!=list(range(1,71)):raise SystemExit("Expected exactly one article per episode 001–070")
    selected=set(args.episode or episodes)
    if not selected<=set(episodes):parser.error("episode must be 1–70")
    if not args.list:
        validate();font=get_font(args.font);args.out.mkdir(parents=True,exist_ok=True)
    manifest=[];coverage=[]
    for post in posts:
        ep=int(post.name[:3])
        if ep not in selected:continue
        text=post.read_text(encoding="utf-8")
        frags=[f for f in FIG_RE.findall(text) if SVG_RE.search(f)]
        keys=sorted(set(range(1,len(frags)+1))|{idx for e,idx in REGISTRY if e==ep})
        coverage.append({"episode":f"{ep:03}","article":post.name,"png_count":len(keys),"status":"画像生成対象" if keys else "HTML表・本文のみ"})
        for idx in keys:
            key=(ep,idx);frag=frags[idx-1] if idx<=len(frags) else None
            filename=f"qc-{ep:03}-{idx:02}.png"
            if key in REGISTRY:title,source,fn=REGISTRY[key];method="Python再計算"
            else:title=caption(frag) or f"第{ep}話の図{idx}";source=post.name;method="既存SVGの画像化"
            print(filename,title,method)
            manifest.append({"episode":f"{ep:03}","figure":idx,"article":post.name,"filename":filename,"title":title,"source":source,"method":method,"placement":"既存figure "+str(idx) if frag else "追加図：要挿入位置確認","original_caption":caption(frag) if frag else "","url":URL+filename})
            if args.list:continue
            target=args.out/filename
            if key in REGISTRY:
                with warnings.catch_warnings():
                    warnings.filterwarnings("error",message=r"Glyph .* missing from font")
                    fig=fn()
                    try:
                        fig.savefig(target,dpi=args.width/fig.get_figwidth())
                    finally:plt.close(fig)
                with Image.open(target) as im:
                    if im.width!=args.width:
                        resized=im.resize((args.width,round(im.height*args.width/im.width)),Image.Resampling.LANCZOS)
                        resized.save(target)
            else:render_svg(frag,target,font,args.width)
            with Image.open(target) as im:im.verify()
    if not args.list:
        for name,records in [("figure-manifest.csv",manifest),("episode-coverage.csv",coverage)]:
            if records:
                with (args.out/name).open("w",encoding="utf-8-sig",newline="") as f:
                    writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    print(f"Figures: {len(manifest)}; episodes checked: {len(coverage)}; no-PNG episodes: {sum(not x['png_count'] for x in coverage)}")
if __name__=="__main__":
    main()
