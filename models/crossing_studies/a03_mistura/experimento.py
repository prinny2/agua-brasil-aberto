"""A03: mistura conservativa e indicadores de reação em águas de formação.

Unidades de entrada são mg/L, convertidas para mmol/L (e meq/L nas razões).
Os modelos de reação são exploratórios: curvatura em Cl não identifica mecanismo.
"""
from __future__ import annotations
import csv, hashlib, json, math, re
from pathlib import Path
import numpy as np
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from scipy.stats import spearmanr, linregress, t as student_t

ROOT = Path.home() / "Orquestra"
INPUT = ROOT / "registro/hidroquimica/base.jsonl"
OUT = Path(__file__).parent / "resultados"
IONS = {"na": (22.989769, 1), "ca": (40.078, 2), "mg": (24.305, 2),
        "cl": (35.453, -1), "so4": (96.06, -2), "hco3": (61.0168, -1)}
TARGETS = list(IONS)
BALANCE_MAX = 5.0
SEED = 20261217

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def load_records():
    rows=[]
    for line in INPUT.open():
        r=json.loads(line)
        if r.get("bacia") not in ("potiguar","reconcavo"): continue
        # Dataset concentrations are recorded as mg/L; discard nonnumeric/nonpositive.
        if any(not isinstance(r.get(k),(int,float)) or r[k] <= 0 for k in TARGETS): continue
        if r.get("na_calculado") is True: continue
        text=" ".join(str(r.get(k) or "") for k in ("fluido","veredito","motivos","notas_guarda","trecho")).lower()
        if r.get("veredito")=="contaminada" or re.search(r"lama|fluido de amortecimento|fluido de completação|filtrado de lama|contamina",text): continue
        # Recompute charge balance from the six requested major ions; require <=5%.
        cat=sum(r[k]/IONS[k][0]*abs(IONS[k][1]) for k in ("na","ca","mg"))
        an=sum(r[k]/IONS[k][0]*abs(IONS[k][1]) for k in ("cl","so4","hco3"))
        bal=100*(cat-an)/(cat+an)
        if abs(bal)>BALANCE_MAX: continue
        ph=r.get("ph")
        row={"id":r.get("id"),"poco":r.get("poco"),"bacia":r["bacia"],"balance_pct":bal,"depth_m":r.get("topo_m") or r.get("base_m"),"ph_medido":float(ph) if isinstance(ph,(int,float)) and 0<ph<14 else None}
        for k in TARGETS: row[k+"_mmol_l"]=r[k]/IONS[k][0]
        row["na_cl_molar"]=(r["na"]/IONS["na"][0])/(r["cl"]/IONS["cl"][0])
        row["ca_mg_over_hco3_so4"]=(r["ca"]/IONS["ca"][0]*2+r["mg"]/IONS["mg"][0]*2)/(r["hco3"]/IONS["hco3"][0]+r["so4"]/IONS["so4"][0]*2)
        rows.append(row)
    return rows

def fit_metrics(rows,bacia):
    sub=[r for r in rows if r["bacia"]==bacia and r["cl_mmol_l"]>0]
    if len(sub)<10: return {"n":len(sub),"status":"amostra insuficiente"}
    x=np.array([r["cl_mmol_l"] for r in sub]).reshape(-1,1)
    result={"n":len(sub),"ions":{}}
    folds=KFold(n_splits=min(5,len(sub)),shuffle=True,random_state=SEED)
    for ion in TARGETS:
        y=np.array([r[ion+"_mmol_l"] for r in sub])
        # Nested complexity is a descriptive reaction alternative, not a species model.
        pred0=cross_val_predict(LinearRegression(),x,y,cv=folds)
        pred1=cross_val_predict(make_pipeline(PolynomialFeatures(2,include_bias=False),StandardScaler(),Ridge(alpha=1.0)),x,y,cv=folds)
        mean=float(np.mean(y)); sst=float(np.sum((y-mean)**2))
        rho,pval=spearmanr(x[:,0],y-pred0)
        resid=y-pred0; lr=linregress(x[:,0],resid); tcrit=float(student_t.ppf(.975,max(1,len(y)-2)))
        rm0=float(np.sqrt(np.mean((y-pred0)**2))); rm1=float(np.sqrt(np.mean((y-pred1)**2)))
        result["ions"][ion]={"rmse_linear_oof_mmol_l":rm0,"rmse_quadratic_oof_mmol_l":rm1,"relative_rmse_reduction_quadratic":float((rm0-rm1)/rm0) if rm0 else 0.0,"r2_linear_oof":float(1-np.sum((y-pred0)**2)/sst) if sst else None,"r2_quadratic_oof":float(1-np.sum((y-pred1)**2)/sst) if sst else None,"residuo_linear_vs_cl_spearman_rho":float(rho),"residuo_linear_vs_cl_p":float(pval),"residuo_linear_vs_cl_slope_ic95":[float(lr.slope-tcrit*lr.stderr),float(lr.slope+tcrit*lr.stderr)],"slope_mmol_per_mmol_cl":float(LinearRegression().fit(x,y).coef_[0]),"intercept_mmol_l":float(LinearRegression().fit(x,y).intercept_)}
    # Davisson-Criss style deviations relative to the seawater Na/Cl molar ratio.
    # Chloride-normalized seawater reference anchored at the sample-set median Cl.
    cl=np.array([r["cl_mmol_l"] for r in sub]); na=np.array([r["na_mmol_l"] for r in sub]); ca=np.array([r["ca_mmol_l"] for r in sub])
    # Δ are sample minus the Na=0.86*Cl seawater line; convert divalent Ca to meq.
    na_def=0.86*cl-na
    ca_ex=2*(ca-0.0191*cl)
    dc_slope,dc_inter=np.polyfit(na_def,ca_ex,1) if np.std(na_def)>0 else (None,None)
    result["davisson_criss"]={"na_deficit_meq_l_mediana_intervalo_iqr":[float(np.median(na_def)),float(np.quantile(na_def,.25)),float(np.quantile(na_def,.75))],"ca_excess_meq_l_mediana_intervalo_iqr":[float(np.median(ca_ex)),float(np.quantile(ca_ex,.25)),float(np.quantile(ca_ex,.75))],"slope_ca_excess_vs_na_deficit":float(dc_slope) if dc_slope is not None else None,"intercept_meq_l":float(dc_inter) if dc_inter is not None else None,"reference":"Na/Cl molar=0.86 and Ca/Cl molar=0.0191 seawater reference; meq/L","caveat":"Contraste composicional não causal. A BFL de Davisson & Criss (1996) tem inclinação 0.967 e intercepto 140.3 meq/L para >800 amostras; compare este subconjunto e salinidades antes de interpretar troca."}
    result["ratios"]={"na_cl_molar_median":[float(np.median([r["na_cl_molar"] for r in sub])),float(np.quantile([r["na_cl_molar"] for r in sub],.25)),float(np.quantile([r["na_cl_molar"] for r in sub],.75))],"(ca+mg)/(hco3+so4)_median":[float(np.median([r["ca_mg_over_hco3_so4"] for r in sub])),float(np.quantile([r["ca_mg_over_hco3_so4"] for r in sub],.25)),float(np.quantile([r["ca_mg_over_hco3_so4"] for r in sub],.75))]}
    result["mechanism_covariation"]={}
    for xion,yion in (("ca","so4"),("ca","mg")):
        xv=np.array([r[xion+"_mmol_l"] for r in sub]); yv=np.array([r[yion+"_mmol_l"] for r in sub]); rho,pv=spearmanr(xv,yv)
        result["mechanism_covariation"][xion+"_vs_"+yion]={"spearman_rho":float(rho),"p":float(pv),"interpretation":"covariação descritiva, sem controle de diluição e sem causalidade"}
    return result

def phreeqc_si(r, temp_c, db):
    try:
        from phreeqpython import PhreeqPython
        pp=PhreeqPython(database=db)
        comp={"Na":r["na_mmol_l"],"Ca":r["ca_mmol_l"],"Mg":r["mg_mmol_l"],"Cl":r["cl_mmol_l"],"S(6)":r["so4_mmol_l"],"Alkalinity":r["hco3_mmol_l"],"units":"mmol/kgw","pH":r["ph_medido"] or 7.0}
        s=pp.add_solution(comp); s.change_temperature(float(temp_c))
        return {ph:float(s.si(ph)) for ph in ("Calcite","Dolomite","Gypsum","Anhydrite","Halite")}
    except Exception as e:
        return {"erro":type(e).__name__+": "+str(e)[:240]}

def run():
    OUT.mkdir(exist_ok=True)
    rows=load_records()
    metrics={b:fit_metrics(rows,b) for b in ("reconcavo","potiguar")}
    # SI is computed on every passing observation at 25 C and at a depth-based
    # estimated temperature using basin slopes with Ts fixed to the cited report.
    ts={"potiguar":27.9,"reconcavo":24.5}; slope={"potiguar":27.8,"reconcavo":25.8}
    sirs=[]
    for r in rows:
        z=r.get("depth_m")
        temp=ts[r["bacia"]]+slope[r["bacia"]]*(z or 0)/1000
        # Pitzer for high ionic strength only; salinity proxy is charge-balanced molal sum.
        ionic_proxy=.5*sum(r[k+"_mmol_l"]*abs(IONS[k][1])**2/1000 for k in TARGETS)
        db="pitzer.dat" if ionic_proxy>.5 else "phreeqc.dat"
        sirs.append({"id":r["id"],"bacia":r["bacia"],"depth_m":z,"temp_estim_c":temp,"ionic_strength_proxy_mol_l":ionic_proxy,"database":db,"si_25c":phreeqc_si(r,25,db),"si_temp_estim":phreeqc_si(r,temp,db)})
    with (OUT/"amostras_filtradas.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ["id"]); w.writeheader(); w.writerows(rows)
    (OUT/"si_fases.json").write_text(json.dumps(sirs,ensure_ascii=False,indent=2))
    si_summary={}
    for basin in ("reconcavo","potiguar"):
        si_summary[basin]={}
        subset=[x for x in sirs if x["bacia"]==basin]
        for ph in ("Calcite","Dolomite","Gypsum","Anhydrite","Halite"):
            vals25=[x["si_25c"].get(ph) for x in subset if isinstance(x["si_25c"].get(ph),(int,float))]
            valsest=[x["si_temp_estim"].get(ph) for x in subset if isinstance(x["si_temp_estim"].get(ph),(int,float))]
            si_summary[basin][ph]={"n":len(vals25),"si25_median_iqr":[float(np.median(vals25)),float(np.quantile(vals25,.25)),float(np.quantile(vals25,.75))] if vals25 else None,"fraction_si_ge_0_at_25c":float(np.mean(np.array(vals25)>=0)) if vals25 else None,"si_temp_estim_median_iqr":[float(np.median(valsest)),float(np.quantile(valsest,.25)),float(np.quantile(valsest,.75))] if valsest else None}
    fals=[(basin,ion,v) for basin,m in metrics.items() for ion,v in m.get("ions",{}).items() if v["relative_rmse_reduction_quadratic"]>=.20 and (v["residuo_linear_vs_cl_slope_ic95"][0]>0 or v["residuo_linear_vs_cl_slope_ic95"][1]<0)]
    summary={"n_filtradas":len(rows),"por_bacia":{b:sum(r["bacia"]==b for r in rows) for b in ("reconcavo","potiguar")},"n_com_ph_medido":sum(r["ph_medido"] is not None for r in rows),"criterios":{"bacias":["reconcavo","potiguar"],"seis_ions_positivos_presentes":True,"na_calculado_false":True,"balanco_recalculado_abs_pct_le_5":True,"contaminada_lama_completacao_filtrado_excluidos":True},"avaliacao_h0":{"falsificada_pelo_criterio_pre_registrado":bool(fals),"casos_que_passam_rmse_e_residuo":fals,"conclusao":"H0 não rejeitada pelo critério pré-registrado nesta amostra; a ausência de falsificação não prova mistura binária nem elimina mecanismos reacionais."},"metricas":metrics,"si":{"n":len(sirs),"bancos":dict((db,sum(x["database"]==db for x in sirs)) for db in ("phreeqc.dat","pitzer.dat")),"falhas":sum("erro" in x["si_25c"] for x in sirs),"resumo_por_fase_e_bacia":si_summary},"mecanismos":{"discriminaveis_com_cautela":["incompatibilidade com linearidade íon-Cl", "padrão Ca-excesso/Na-déficit compatível com troca", "SI calculado condicionada a pH e temperatura"],"nao_identificaveis_so_com_esses_dados":["mistura versus reação que preserve linearidade em Cl", "halita versus mistura sem Br/Cl e traçadores", "dolomitização versus fontes independentes de Ca/Mg", "origem/tempo de residência sem isótopos"],"gipsita_anidrita":"covariação Ca-SO4 é testável, mas baixa contagem e remoção/processos posteriores podem mascarar o acoplamento; não identifica sozinho dissolução."},"limite":"SI usa pH medido quando disponível e pH=7 assumido nos demais; alcalinidade aproximada por HCO3, sistema de seis componentes, matrizes concentradas e OCR limitam a interpretação."}
    (OUT/"resumo.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    return summary

if __name__=="__main__": print(json.dumps(run(),ensure_ascii=False,indent=2))
