from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REGIMES=("good","moderate","severe")
POLICY_ORDER=("C1","C2","C3","C4-Mean","C4-Risk-0.05","C4-Risk-0.10","C4-Risk-0.20","C4-Risk-0.50","C5-MILP")
MODE_ORDER=("aligned_constant","mean_matched_constant","variable_noisy")
CASE_ORDER=("H0_Baseline","H1a_SW_C4Risk","H1b_SW_C5MILP","H2_HW_2Pads","H3_HW_GoodAlign","H4_HW_5kW","H5_Combined")
COLORS={"aligned_constant":"#4C78A8","mean_matched_constant":"#F2A541","variable_noisy":"#D9534F"}
CASE_COLORS={"H0_Baseline":"#777777","H1a_SW_C4Risk":"#59A14F","H1b_SW_C5MILP":"#8CD17D","H2_HW_2Pads":"#4E79A7","H3_HW_GoodAlign":"#76B7B2","H4_HW_5kW":"#A0CBE8","H5_Combined":"#B07AA1"}

def _save(fig,outdir,name):
    outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    fig.savefig(outdir/f"{name}.png",dpi=300,bbox_inches="tight")
    fig.savefig(outdir/f"{name}.pdf",bbox_inches="tight")
    plt.close(fig)

def fig1_variability_effect(summary_csv,outdir):
    df=pd.read_csv(summary_csv); df=df[df.wpt_mode.isin(MODE_ORDER)]
    policies=list(dict.fromkeys(df.policy.tolist()))
    fig,axes=plt.subplots(1,len(policies),figsize=(5.5*len(policies),5.0),sharey=True)
    if len(policies)==1: axes=[axes]
    width=.23; x=np.arange(len(REGIMES))
    for ax,policy in zip(axes,policies):
        sub=df[df.policy==policy]
        annotations=None
        for j,mode in enumerate(MODE_ORDER):
            q=sub[sub.wpt_mode==mode].set_index("regime").reindex(REGIMES)
            y=q.completion_rate_mean.to_numpy(dtype=float)*100.0
            err=q.completion_rate_sd.to_numpy(dtype=float)*100.0
            ax.bar(x+(j-1)*width,y,width,yerr=err,capsize=3,label=mode.replace("_"," "),color=COLORS[mode])
            if mode=="variable_noisy":annotations=q
        if annotations is not None:
            for idx in range(len(annotations)):
                rho_mean=float(annotations.iloc[idx]["rho_mean"]); rho_eff=float(annotations.iloc[idx]["rho_eff"])
                if np.isfinite(rho_mean):
                    ax.text(x[idx],106,f"ρ_mean={rho_mean:.2f}\nρ_eff={rho_eff:.2f}",ha="center",va="top",fontsize=7,color="#222222")
        ax.set_ylim(0,118); ax.set_title(policy); ax.set_xticks(x,REGIMES); ax.set_xlabel("Alignment regime")
        ax.grid(axis="y",alpha=.25)
    axes[0].set_ylabel("Task completion rate (%)")
    handles,labels=axes[-1].get_legend_handles_labels()
    fig.suptitle("WPT variability and logistics performance",y=.99,fontweight="bold")
    fig.legend(handles,labels,loc="upper center",bbox_to_anchor=(.5,.945),ncol=3,frameon=False)
    fig.subplots_adjust(left=.07,right=.99,top=.82,bottom=.16,wspace=.13)
    _save(fig,outdir,"fig1_variability_effect")

def fig2_policy_tradeoff(summary_csv,outdir):
    df=pd.read_csv(summary_csv)
    if set(df.policy.unique()) != set(POLICY_ORDER): raise ValueError(f"policy figure requires exactly {POLICY_ORDER}; found {sorted(df.policy.unique())}")
    fig,axes=plt.subplots(1,2,figsize=(18,5.4)); x=np.arange(len(POLICY_ORDER)); width=.24
    for ax,metric,title,scale,ylabel in ((axes[0],"completion_rate","Completion rate",100.,"Task completion rate (%)"),(axes[1],"mean_censored_waiting_delay_s","Censored waiting delay",1/60.,"Censored waiting delay (min)")):
        for j,regime in enumerate(REGIMES):
            g=df[df.regime==regime].set_index("policy").reindex(POLICY_ORDER)
            y=g[metric+"_mean"].to_numpy(dtype=float)*scale
            e=g[metric+"_sd"].to_numpy(dtype=float)*scale
            ax.bar(x+(j-1)*width,y,width,yerr=e,capsize=2,label=regime,color=plt.get_cmap("Set2")(j))
        ax.set_title(title); ax.set_xticks(x,POLICY_ORDER,rotation=35,ha="right"); ax.set_ylabel(ylabel); ax.grid(axis="y",alpha=.25)
    axes[0].legend(title="Regime",frameon=False); fig.suptitle("Policy performance and horizon-censored delay",fontweight="bold")
    fig.tight_layout(); _save(fig,outdir,"fig3_policy_tradeoff")

def fig3_sizing_heatmap(summary_csv,outdir):
    df=pd.read_csv(summary_csv); fig,axes=plt.subplots(1,3,figsize=(15.5,5.1),sharey=True)
    powers=sorted(df.nominal_power_kw.unique()); pads=sorted(df.num_pads.unique())
    image=None
    for ax,regime in zip(axes,REGIMES):
        g=df[df.alignment_regime==regime]
        values=g.pivot(index="num_pads",columns="nominal_power_kw",values="completion_rate_mean").reindex(index=pads,columns=powers).to_numpy(dtype=float)*100.0
        feasible=g.pivot(index="num_pads",columns="nominal_power_kw",values="feasible_95").reindex(index=pads,columns=powers).to_numpy(dtype=bool)
        image=ax.imshow(values,origin="lower",aspect="auto",cmap="viridis",vmin=0,vmax=100)
        ax.set_title(regime); ax.set_xticks(range(len(powers)),[f"{v:g}" for v in powers]); ax.set_yticks(range(len(pads)),pads)
        ax.set_xlabel("Nominal WPT power (kW)")
        for i in range(len(pads)):
            for j in range(len(powers)):
                ax.text(j,i,f"{values[i,j]:.1f}%",ha="center",va="center",color="white" if values[i,j]<65 else "black",fontweight="bold" if feasible[i,j] else "normal",fontsize=8)
                if feasible[i,j]:ax.scatter(j,i,marker="s",s=230,facecolors="none",edgecolors="#111111",linewidths=1.5)
        ax.set_xticks(np.arange(-.5,len(powers),1),minor=True); ax.set_yticks(np.arange(-.5,len(pads),1),minor=True); ax.grid(which="minor",color="white",linewidth=1.5); ax.tick_params(which="minor",bottom=False,left=False)
    axes[0].set_ylabel("Number of charging pads")
    fig.suptitle("Infrastructure sizing: service completion by pad count and rated power",fontweight="bold")
    fig.subplots_adjust(left=.07,right=.87,top=.84,bottom=.16,wspace=.22)
    cax=fig.add_axes((.90,.19,.018,.60))
    if image is None: raise ValueError("No sizing heatmap generated; check alignment regimes in input CSV")
    fig.colorbar(image,cax=cax,label="Mean task completion rate (%)")
    _save(fig,outdir,"fig5_sizing_heatmap")

def fig4_sw_vs_hw(summary_csv,outdir):
    df=pd.read_csv(summary_csv); df=df.set_index("case").reindex(CASE_ORDER).reset_index()
    labels=[x.replace("_","\n") for x in CASE_ORDER]; y=np.arange(len(CASE_ORDER))
    fig,axes=plt.subplots(1,2,figsize=(14,6.2),sharey=True)
    for ax,metric,title,scale,xlabel in ((axes[0],"completion_rate","Completion rate",100.,"Completion rate (%)"),(axes[1],"mean_censored_waiting_delay_s","Censored waiting delay",1/60.,"Censored waiting delay (min)")):
        val=df[metric+"_mean"].to_numpy(dtype=float)*scale; err=df[metric+"_sd"].to_numpy(dtype=float)*scale
        ax.barh(y,val,xerr=err,capsize=3,color=[CASE_COLORS[c] for c in CASE_ORDER])
        ax.set_title(title); ax.set_xlabel(xlabel); ax.grid(axis="x",alpha=.25); ax.invert_yaxis()
    axes[0].set_yticks(y,labels); fig.suptitle("Software and hardware interventions vs baseline",fontweight="bold")
    from matplotlib.patches import Patch
    legend=[Patch(color="#777777",label="Baseline"),Patch(color="#59A14F",label="Software"),Patch(color="#4E79A7",label="Hardware"),Patch(color="#B07AA1",label="Combined")]
    fig.legend(handles=legend,loc="lower center",ncol=4,frameon=False); fig.tight_layout(rect=(0,.07,1,1)); _save(fig,outdir,"fig8_sw_vs_hw")

def generate_all_figures(variability_csv="results/pilot_exp1/summary.csv",policy_csv="results/pilot_exp2/summary.csv",sizing_csv="results/pilot_exp3/sizing_summary.csv",swhw_csv="results/pilot_exp3/swhw_summary.csv",outdir="results/figures"):
    for path in (variability_csv,policy_csv,sizing_csv,swhw_csv):
        if not Path(path).is_file(): raise FileNotFoundError(f"Required figure input not found: {path}")
    fig1_variability_effect(variability_csv,outdir)
    fig2_policy_tradeoff(policy_csv,outdir)
    fig3_sizing_heatmap(sizing_csv,outdir)
    fig4_sw_vs_hw(swhw_csv,outdir)
    names=("fig1_variability_effect","fig3_policy_tradeoff","fig5_sizing_heatmap","fig8_sw_vs_hw")
    return [Path(outdir)/f"{name}.{ext}" for name in names for ext in ("png","pdf")]
