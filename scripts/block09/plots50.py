"""Plot and score the same 50 days for each model and source."""
import pandas as pd
import numpy as np
methods = ["Linear", "Random Forest", "AutoGluon", "Chronos"]
seasons = ["Winter", "Spring", "Summer", "Autumn"]
import matplotlib.pyplot as plt
import matplotlib.dates as md

ink="#19334a"
teal="#007865"
orange="#bd4c16"
blue="#2466af"
purple="#764394"
units={"GPP":"µmol CO₂ m⁻² s⁻¹","ET":"mm/h","SHF":"W m⁻²","NEE":"µmol CO₂ m⁻² s⁻¹"}
members=["m1","m2","m3","m4"]
colors=[teal,orange,blue,purple]

def style(ax):
    ax.spines[:].set_visible(False)
    ax.grid(axis="y",color="#dce4e8",lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=ink,length=0,pad=6,labelsize=9)
    ax.margins(x=.025,y=.10)

def title(ax,s):
    ax.set_title(s,loc="left",weight="bold",color=ink,fontsize=11,pad=9)

def legend(ax,n=3):
    ax.legend(loc="lower right",bbox_to_anchor=(1,1),frameon=False,ncol=n,fontsize=9,
              columnspacing=1.1,handlelength=1.8,borderaxespad=0)

def hours(ax):
    style(ax)
    ax.xaxis.set_major_locator(md.HourLocator(byhour=[0,4,8,12,16,20,23]))
    ax.xaxis.set_major_formatter(md.DateFormatter("%H:%M"))

def dates(data,days):
    fig,axes=plt.subplots(4,1,figsize=(11,8.2),sharex=True,layout="constrained")
    for ax,y,c in zip(axes,units,[teal,blue,orange,purple]):
        series=data[y].resample("D").mean()
        ax.plot(series.index,series,c=c,lw=.85)
        ax.scatter(days,series.loc[days],s=28,c=orange,edgecolor="white",lw=.5,zorder=3,label="50 test days")
        style(ax);title(ax,y+"  ·  daily mean  ·  "+units[y]);legend(ax)
        ax.xaxis.set_major_locator(md.YearLocator())
        ax.xaxis.set_major_formatter(md.DateFormatter("%Y"))
    plt.show()

def day(p,date,target,source):
    a=p[(p.start==pd.Timestamp(date))&(p.target==target)&(p.source==source)]
    return a.pivot(index="time",columns="method",values="m0")[methods].assign(
        Reference=a.drop_duplicates("time").set_index("time").reference)

def scores(p):
    rows=[]
    for keys,g in p.groupby(["target","method","source"]):
        error=g.m0-g.reference
        rows.append([*keys,np.sqrt(error.pow(2).mean()),1-error.pow(2).sum()/((g.reference-g.reference.mean())**2).sum()])
    s=pd.DataFrame(rows,columns=["Flux","Method","Weather","RMSE","R²"])
    return s.pivot(index=["Flux","Method"],columns="Weather",values=["RMSE","R²"]).reindex(
        pd.MultiIndex.from_product([list(units),methods],names=["Flux","Method"])).reindex(
        columns=pd.MultiIndex.from_product([["RMSE","R²"],["Tower","ERA5"]]))

def daily(p):
    a=p.copy()
    a["variance"]=a[members].var(axis=1)
    a["squared"]=(a[members].mean(axis=1)-a.reference)**2
    s=a.groupby(["source","target","method","start","season"])[["variance","squared"]].mean().pow(.5)
    return s.rename(columns={"variance":"spread","squared":"RMSE"}).reset_index()

def panels(compare):
    if compare:
        for y in units:
            yield [(y,"Tower"),(y,"ERA5")]
    else:
        for group in [list(units)[:2],list(units)[2:]]:
            yield [(y,"Tower") for y in group]

def heading(y,source):
    return y+"  ·  "+("Site climate" if source=="Tower" else "ERA5")

def finish(fig,axes):
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,ncol=len(labels),loc="upper center",frameon=False)
    fig.tight_layout(rect=(0,0,1,.95),h_pad=1.5)
    plt.show()

def examples(p,dates,compare=False):
    for pair in panels(compare):
        fig,axes=plt.subplots(len(dates),2,figsize=(12,2.38*len(dates)+.45),
                              sharey="row" if compare else "col",squeeze=False)
        for row,date in enumerate(dates):
            for ax,(y,src) in zip(axes[row],pair):
                a=day(p,date,y,src)
                for name,c in zip(methods,colors):
                    ax.plot(a.index.hour,a[name],color=c,label=name,lw=1.65)
                ax.plot(a.index.hour,a.Reference,color=ink,label="Reference",lw=2.2,marker=".",ms=4)
                style(ax)
                ax.set_xticks([0,6,12,18,23],["00:00","06:00","12:00","18:00","23:00"])
                title(ax,heading(y,src)+"    /    "+pd.Timestamp(date).strftime("%d %b %Y"))
                ax.set_ylabel(units[y],fontsize=9)
        finish(fig,axes)

def scatter(p,compare=False):
    for flux in (list(units) if compare else [0,2]):
        fig,axes=plt.subplots(2,4,figsize=(13,7.2),layout="constrained")
        for i,ax in enumerate(axes.flat):
            y=flux if compare else list(units)[flux+i//4]
            src="ERA5" if compare and i%2 else "Tower"
            j=i//2 if compare else i%4
            pool=p[p.target==y]
            if not compare:
                pool=pool[pool.source=="Tower"]
            a=pool[(pool.method==methods[j])&(pool.source==src)]
            x,z=a.reference,a.m0
            rmse=np.sqrt(((z-x)**2).mean())
            r2=1-((z-x)**2).sum()/((x-x.mean())**2).sum()
            low,high=pool[["reference","m0"]].min().min(),pool[["reference","m0"]].max().max()
            pad=.045*(high-low)
            limits=[low-pad,high+pad]
            style(ax)
            ax.scatter(x,z,s=8,color=colors[j],alpha=.29,edgecolors="none")
            ax.plot(limits,limits,color=ink,lw=1)
            ax.set(xlim=limits,ylim=limits,aspect="equal",xlabel="Reference")
            if i%4==0:
                ax.set_ylabel("Predicted "+y+" ("+units[y]+")")
            title(ax,methods[j]+" · "+(("Site" if src=="Tower" else src) if compare else y))
            ax.text(.035,.96,f"RMSE {rmse:.3f}\nR² {r2:.2f}",transform=ax.transAxes,
                    va="top",color=ink,fontsize=10,bbox=dict(facecolor="white",alpha=.85,edgecolor="none"))
        fig.suptitle((flux+"   /   Site climate and ERA5" if compare else "Site climate")+
                     "    ·    1,200 hourly estimates per panel",color=ink)
        plt.show()

def errors(p,compare=False):
    import calendar
    for pair in panels(compare):
        fig,axes=plt.subplots(3,2,figsize=(12,7.85),sharey="row" if compare else False)
        for col,(y,src) in enumerate(pair):
            a=p[(p.target==y)&(p.source==src)]
            error=(a.m0-a.reference).abs()
            for row,(name,key,idx) in enumerate([
                    ("Hour",a.time.dt.hour,range(24)),
                    ("Month",a.time.dt.month,range(1,13)),
                    ("Year",a.time.dt.year,sorted(a.year.unique()))]):
                ax=axes[row,col]
                mae=error.groupby([key,a.method]).mean().unstack().reindex(idx)
                for m,c in zip(methods,colors):
                    ax.plot(mae.index,mae[m],color=c,marker="o",ms=3.6,lw=1.6,label=m)
                style(ax)
                if row==0:
                    ax.set_xticks([0,3,6,9,12,15,18,21,23])
                else:
                    counts=a.start.groupby(key).nunique().reindex(idx,fill_value=0)
                    ax.set_xticks(idx,[(calendar.month_abbr[k] if row==1 else str(k))+
                                      f"\n({counts[k]})" for k in idx])
                    for k in counts[counts==0].index:
                        ax.axvspan(k-.45,k+.45,color="#e5eaef")
                ax.set_ylabel("MAE ("+units[y]+")",fontsize=9)
                title(ax,heading(y,src)+"    /    "+name)
        for row in axes:
            for ax in row:
                peak=max(np.nanmax(line.get_ydata()) for panel in (row if compare else [ax]) for line in panel.lines)
                ax.set_ylim(0,peak*1.12)
        finish(fig,axes)

def first_day(reference,site,era5=None):
    fig,axes=plt.subplots(2,2,figsize=(11,5.6))
    for ax,y in zip(axes.flat,units):
        style(ax)
        x=reference.index.hour
        ax.plot(x,reference[y],color=ink,marker=".",lw=2,label="Reference")
        ax.plot(x,site[y],color=teal,lw=2,label="Site climate")
        if era5 is not None:
            ax.plot(x,era5[y],color=orange,lw=2,label="ERA5")
        ax.set_xticks([0,6,12,18,23],["00:00","06:00","12:00","18:00","23:00"])
        title(ax,f"{y}  ({units[y]})    /    Random Forest   ·   {reference.index[0]:%d %b %Y}")
    finish(fig,axes)

def ensemble(rows):
    fig,axes=plt.subplots(3,2,figsize=(12,7.8),sharex=True,sharey="row",layout="constrained")
    y=rows.target.iloc[0]
    for j,m in enumerate(methods[:2]):
        a=rows[rows.method==m].sort_values("time")
        x=a.time.dt.hour
        top,mid,bot=axes[:,j]
        for k,c in enumerate(colors):
            top.plot(x,a[members[k]],color=c,lw=1.6,label=f"− W{k+1}")
        mid.fill_between(x,a["mean"]-a.sd,a["mean"]+a.sd,color="#a4cbee",label="Mean ± SD")
        mid.plot(x,a["mean"],color=blue,lw=2,label="Mean")
        mid.plot(x,a.reference,color=ink,lw=2,label="Reference")
        bot.bar(x,(a["mean"]-a.reference).abs(),color="#efbea8",label="Absolute error")
        bot.plot(x,a.sd,color=blue,lw=2,marker=".",label="SD")
        for ax in axes[:,j]:
            style(ax)
            ax.set_xticks([0,4,8,12,16,20,23])
            legend(ax,4)
        title(top,m)
        bot.set_xlabel("Hour of day")
    for ax,label in zip(axes[:,0],["Members","Ensemble mean","Error and SD"]):
        ax.set_ylabel(label)
    fig.suptitle(f"{heading(y,rows.source.iloc[0])}   ({units[y]})   /   {a.time.iloc[0]:%d %b %Y}",color=ink)
    plt.show()

def set_limits(axes):
    for row in axes:
        high=max(np.nanmax(line.get_ydata()) for ax in row for line in ax.lines)
        for ax in row:
            ax.set_ylim(0,high*1.12)

def weekly_bands(w,source):
    a=w[w.source==source].copy()
    a["estimate"]=a[members].mean(axis=1)
    a["sd"]=a[members].std(axis=1)
    a["lower"]=a.estimate-2*a.sd
    a["upper"]=a.estimate+2*a.sd
    a["covered"]=a.reference.between(a.lower,a.upper)
    return a

def week_plots(w,source):
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    a=weekly_bands(w,source)
    weather="Site climate" if source=="Tower" else source
    for season in ["Spring","Summer","Autumn","Winter"]:
        sub=a[a.start.dt.month.mod(12).floordiv(3)==seasons.index(season)]
        for pair in [("GPP","ET"),("SHF","NEE")]:
            fig,axes=plt.subplots(4,2,figsize=(13,8.5),sharey="row",sharex="col",layout="constrained")
            for j,start in enumerate(sorted(sub.start.unique())):
                t=pd.Timestamp(start)
                for i in range(4):
                    y=pair[i//2]
                    m=methods[i%2]
                    c=[teal,orange][i%2]
                    label=["LM","RF"][i%2]
                    ax=axes[i,j]
                    b=sub[(sub.start==t)&(sub.target==y)&(sub.method==m)].sort_values("time")
                    style(ax)
                    ax.fill_between(b.time,b.lower,b.upper,color=c,alpha=.21,lw=0)
                    ax.plot(b.time,b.reference,color=ink,lw=1.1)
                    ax.plot(b.time,b.estimate,color=c,lw=1.65)
                    ax.xaxis.set_major_locator(md.DayLocator())
                    ax.xaxis.set_major_formatter(md.DateFormatter("%d %b"))
                    ax.grid(axis="x",color="#e8edf0",lw=.7)
                    ax.set_xlim(t,t+pd.Timedelta(hours=167))
                    ax.set_title(f"Coverage {b.covered.mean():.0%}",loc="right",color=ink,fontsize=9,pad=5)
                    if j==0:ax.set_ylabel(y+" · "+label+"\n"+units[y],fontsize=9)
                    if i==0:title(ax,f"{t:%d %b %Y} to {t+pd.Timedelta(days=6):%d %b %Y}")
            for k,y in enumerate(pair):
                group=sub[sub.target==y]
                low=group[["reference","lower"]].min().min()
                high=group[["reference","upper"]].max().max()
                pad=(high-low)*.08
                for ax in axes[2*k:2*k+2].flat:
                    ax.set_ylim(low-pad,high+pad)
            fig.suptitle(f"{season}    /    {weather}    ·    {pair[0]} and {pair[1]}",color=ink,weight="bold")
            fig.legend(handles=[Line2D([],[],color=teal,lw=2,label="Linear model (LM)"),
                                Line2D([],[],color=orange,lw=2,label="Random Forest (RF)"),
                                Line2D([],[],color=ink,lw=1.2,label="Reference"),
                                Patch(facecolor=ink,alpha=.2,label="Ensemble mean ± 2 SD")],
                       loc="outside lower center",ncol=4,frameon=False)
            plt.show()

def profiles(p,source):
    a=p[p.source==source].copy()
    a["hour"]=a.time.dt.hour
    a["sd"]=a[members].std(axis=1)
    curves=a.groupby(["target","method","season","hour"]).sd.mean()
    fig,axes=plt.subplots(4,2,figsize=(12,9.3),sharey="row",sharex=True,layout="constrained")
    for i,y in enumerate(units):
        for j,m in enumerate(methods[:2]):
            ax=axes[i,j]
            style(ax)
            for season,c in zip(["Spring","Summer","Autumn","Winter"],[teal,orange,purple,blue]):
                b=curves.loc[y,m,season]
                k=b.idxmax()
                ax.plot(b.index,b,color=c,lw=1.8,label=season)
                ax.scatter(k,b[k],color=c,s=48,edgecolor="white",lw=.8,zorder=4)
            ax.set_xticks([0,3,6,9,12,15,18,21,23])
            if j==0:ax.set_ylabel(y+" SD\n"+units[y],fontsize=9)
            if i==0:title(ax,m)
            if i==3:ax.set_xlabel("Hour of day")
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="outside lower center",ncol=4,frameon=False)
    set_limits(axes)
    fig.suptitle("Mean hourly SD   /   "+("Site climate" if source=="Tower" else source),color=ink)
    plt.show()

def uncertainty(d,source):
    fig,axes=plt.subplots(4,4,figsize=(13,10.5),sharey="row",layout="constrained")
    for i,y in enumerate(units):
        for j,m in enumerate(methods):
            ax=axes[i,j]
            g=d[(d.target==y)&(d.method==m)&(d.source==source)]
            for season,c in zip(["Spring","Summer","Autumn","Winter"],[teal,orange,purple,blue]):
                s=g[g.season==season]
                ax.scatter(s.spread,s.RMSE,c=c,label=season,s=24,alpha=.84,edgecolors="white",lw=.3)
            style(ax)
            ax.set_xlim(left=0)
            rho=g.spread.corr(g.RMSE,method="spearman")
            title(ax,f"{m}   ·   ρ = {rho:.2f}")
            if j==0:ax.set_ylabel(y+" RMSE\n"+units[y],fontsize=9)
            if i==3:ax.set_xlabel("Daily spread")
        axes[i,0].set_ylim(0,1.1*d.loc[(d.target==y)&(d.source==source),"RMSE"].max())
        xmax=1.1*d.loc[(d.target==y)&(d.source==source),"spread"].max()
        for ax in axes[i]:ax.set_xlim(0,xmax)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc="outside lower center",ncol=4,frameon=False)
    fig.suptitle("Daily spread and error   /   "+("Site climate" if source=="Tower" else source),color=ink)
    plt.show()

def method_day(test,predictions,weather):
    fig,axes=plt.subplots(2,2,figsize=(12,6))
    for ax,y in zip(axes.flat,units):
        style(ax)
        for name,c in zip(methods,colors):
            ax.plot(test.index.hour,predictions[name][y],color=c,label=name,lw=1.6)
        ax.plot(test.index.hour,test[y],color=ink,label="Reference",lw=2,marker=".",ms=4)
        ax.set_xticks([0,6,12,18,23],["00:00","06:00","12:00","18:00","23:00"])
        ax.set_ylabel(units[y])
        title(ax,f"{y}   /   {weather}   ·   {test.index[0]:%d %b %Y}")
    finish(fig,axes)
