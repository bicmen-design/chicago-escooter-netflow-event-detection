"""Revised Figures 1-3 with numerical labels (reviewer comment 12).
Run from the project root: python scripts/revision_figures.py"""
import pandas as pd, numpy as np, matplotlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True); TABLES.mkdir(parents=True, exist_ok=True)
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
X=pd.read_excel(TABLES / 'phase4_critical_event_prediction.xlsx',sheet_name=None)
O=str(FIGURES)+'/'
C_REG='#7f8c9a'; C_DIR='#1f5f8b'; C_ML='#1f5f8b'; C_BL='#c0392b'
# ---- Figure 1: RMSE vs PR-AUC (label overlap fixed) ----
d=pd.DataFrame({'m':['Persistence t−1','Seasonal t−24','Seasonal t−168','Random Forest','LightGBM','XGBoost'],
 'rmse':[7.6968,7.4736,7.4323,5.6949,5.6613,5.6557],'pr':[0.3242,0.3347,0.3371,0.2730,0.2740,0.2727]})
fig,ax=plt.subplots(figsize=(7.5,5))
off={'Seasonal t−168':(6.55,0.345),'Seasonal t−24':(7.05,0.305),'Persistence t−1':(7.75,0.290),
     'LightGBM':(6.05,0.300),'Random Forest':(6.15,0.262),'XGBoost':(5.75,0.225)}
for _,r in d.iterrows():
    ml=r.m in ['Random Forest','LightGBM','XGBoost']
    ax.scatter(r.rmse,r.pr,s=55,color=C_ML if ml else C_BL,marker='o' if ml else 's',zorder=3)
    tx,ty=off[r.m]
    ax.annotate(f"{r.m}\nRMSE {r.rmse:.3f} | PR-AUC {r.pr:.3f}",(r.rmse,r.pr),xytext=(tx,ty),textcoords='data',ha='center',va='center',fontsize=8.5,
                arrowprops=dict(arrowstyle='-',lw=0.6,color='0.55',shrinkA=2,shrinkB=4))
ax.axhline(0.1720,ls='--',lw=0.9,color='0.4'); ax.text(6.55,0.1755,'No-skill PR-AUC (prevalence = 0.172)',fontsize=8.5,color='0.3',ha='center')
ax.scatter([],[],color=C_ML,marker='o',label='Machine-learning regressors'); ax.scatter([],[],color=C_BL,marker='s',label='Lag-based benchmarks')
ax.legend(frameon=False,loc='lower right',bbox_to_anchor=(1,0.08),fontsize=9)
ax.set_xlim(5.3,8.25); ax.set_ylim(0.16,0.36); ax.set_xlabel('NetFlow RMSE, 2025 test (lower is better)'); ax.set_ylabel('Q90 critical-event PR-AUC (higher is better)')
fig.tight_layout(); fig.savefig(O+'Figure1_rmse_vs_prauc.png',dpi=600); fig.savefig(O+'Figure1_rmse_vs_prauc.pdf'); plt.close()
# ---- Figure 2: F1 bars with numbers ----
a=X['ObjectiveAlignment']; x=np.arange(3); w=0.36
fig,ax=plt.subplots(figsize=(7,4.3))
b1=ax.bar(x-w/2,a.Regression_F1,w,color=C_REG,label='Regression-derived LightGBM')
b2=ax.bar(x+w/2,a.Direct_F1,w,color=C_DIR,label='Direct LightGBM classifier')
for bars in (b1,b2):
    for b in bars: ax.text(b.get_x()+b.get_width()/2,b.get_height()+0.012,f"{b.get_height():.3f}",ha='center',va='bottom',fontsize=9.5,fontweight='bold')
ax.set_xticks(x,['Q80','Q90 (main)','Q95']); ax.set_ylim(0,0.72); ax.set_ylabel('F1-score, 2025 test'); ax.set_xlabel('Critical-event threshold')
ax.legend(frameon=False,loc='upper right',fontsize=9)
fig.tight_layout(); fig.savefig(O+'Figure2_f1_objective_alignment.png',dpi=600); fig.savefig(O+'Figure2_f1_objective_alignment.pdf'); plt.close()
# ---- Figure 3: SHAP top 15 with numbers ----
s=X['SHAPFeatureImportance'].sort_values('mean_abs_shap',ascending=False).head(15).iloc[::-1]
grp={'demand_lag':'Recent demand','doy':'Annual temporal','dayofyear':'Annual temporal','hour':'Daily temporal','abs_imbalance':'Historical imbalance',
     'netflow':'NetFlow history','dayofweek':'Weekly temporal','dow':'Weekly temporal','community_area':'Spatial location'}
def g(f):
    for k,v in grp.items():
        if f.startswith(k): return v
gc={'Recent demand':'#1f5f8b','Annual temporal':'#d08c2c','Daily temporal':'#5a9e6f','Historical imbalance':'#8e5ea2','NetFlow history':'#c0392b','Weekly temporal':'#7f8c9a','Spatial location':'#4a4a4a'}
s['g']=s.feature.map(g)
fig,ax=plt.subplots(figsize=(7,5.4))
bars=ax.barh(s.feature,s.mean_abs_shap,color=s.g.map(gc))
for b,v in zip(bars,s.mean_abs_shap): ax.text(v+0.004,b.get_y()+b.get_height()/2,f"{v:.3f}",va='center',fontsize=9)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=gc[k],label=k) for k in gc if k in set(s.g)],frameon=False,loc='lower right',fontsize=8.5,title='Feature group',title_fontsize=9)
ax.set_xlim(0,0.46); ax.set_xlabel('Mean absolute SHAP value (Q90 direct classifier, n = 20,000)')
fig.tight_layout(); fig.savefig(O+'Figure3_shap_top15.png',dpi=600); fig.savefig(O+'Figure3_shap_top15.pdf'); plt.close()
print(s[['feature','mean_abs_shap','g']].to_string())
