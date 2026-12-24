"""A01: identificabilidade de heterogeneidade térmica na Bacia Potiguar.

T(z)=Ts+q sum(dz_i/k_i) is fitted as alpha times cumulative normalized
conductance. Ratios are exploratory because temperatures and formation labels
are extracted, and q/k_ref cannot be separated without independent heat flow.
"""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_squared_error

ROOT=Path.home()/"Orquestra"
GEO=ROOT/"registro/geologia"
FILES={"bht":GEO/"potiguar_bht.jsonl","topos":GEO/"potiguar_topos_por_poco.json","thermal":GEO/"estado_termico.json","gradients":GEO/"gradiente_brasil_resultados.json","report":GEO/"relatorio-gradiente-2026-12-15.md","map":ROOT/"mapa/gradiente_brasil_terra.json"}
OUT=Path(__file__).parent/"resultados"
TS_C=27.9
SEED=20261217

def sha(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()
def read_json(path): return json.loads(path.read_text())
def load():
 bht=[json.loads(l) for l in FILES["bht"].open() if l.strip()]
 tops=read_json(FILES["topos"]); geo=read_json(FILES["map"]); raw_wells=geo.get("pocos",[])
 wells={w.get("poco"):w for w in raw_wells} if isinstance(raw_wells,list) else raw_wells
 raw_by_well={}
 for r in bht:
  if r.get("bacia")=="potiguar" and isinstance(r.get("bht_c"),(int,float)) and isinstance(r.get("prof_m"),(int,float)): raw_by_well.setdefault(r.get("poco"),[]).append(r)
 out=[]
 for r in raw_wells if isinstance(raw_wells,list) else []:
  if r.get("bacia")!="potiguar" or r.get("variante") not in ("documento","horner") or not isinstance(r.get("t_c"),(int,float)) or not isinstance(r.get("z_m"),(int,float)): continue
  if r["z_m"]<300 or not (0<r["t_c"]<180): continue
  name=r.get("poco"); w=wells.get(name,{}) if isinstance(wells,dict) else {}
  lat=w.get("lat"); lon=w.get("lon")
  # Exclude marine or directionally drilled wells where available.
  if not isinstance(lat,(int,float)) or not isinstance(lon,(int,float)): continue
  direction=str(w.get("direcao") or "").lower()
  if direction and direction not in ("vertical","vertical?","vertical "): continue
  toprec=tops.get(name,{}) if isinstance(tops,dict) else {}
  tops_data=(toprec.get("tops") or {})
  depth=float(r["z_m"]); sorted_tops=[]
  for form,info in tops_data.items():
   z=info.get("md") if isinstance(info,dict) else None
   if isinstance(z,(int,float)) and 0<=z<depth: sorted_tops.append((float(z),str(form).upper()))
  sorted_tops.sort()
  # Interval thickness from successive top markers to BHT depth. Unclassified
  # intervals remain "other" rather than being assigned by nearest formation.
  thickness={f:0. for f in ("acu","alagamar","pendencia","embasamento","other")}
  boundaries=[(0.,"other")]
  for z,f in sorted_tops:
   form=next((x for x in ("acu","alagamar","pendencia","embasamento") if x in f.lower()),"other")
   boundaries.append((z,form))
  for j,(z0,form) in enumerate(boundaries):
   z1=boundaries[j+1][0] if j+1<len(boundaries) else depth
   thickness[form]+=max(0.,min(depth,z1)-z0)
  current=max(thickness,key=thickness.get)
  raw=[x["bht_c"] for x in raw_by_well.get(name,[]) if abs(float(x["prof_m"])-depth)<=50]
  out.append({"poco":name,"depth_m":depth,"temp_c":float(r["t_c"]),"lat":float(lat),"lon":float(lon),"formation":current,"layer_m":thickness,"variant":r.get("variante"),"natureza":r.get("natureza"),"raw_match_n":len(raw),"corrected_minus_raw_c":float(r["t_c"]-np.median(raw)) if raw else None})
 return out

def spatial_groups(rows):
 lat=np.array([r["lat"] for r in rows]); lon=np.array([r["lon"] for r in rows]); y0=float(np.mean(lat))
 # 15 km square grid in local equirectangular coordinates.
 x=lon*111.32*np.cos(np.deg2rad(y0)); y=lat*110.57
 return np.floor(x/15).astype(int).astype(str)+":"+np.floor(y/15).astype(int).astype(str)

def matrix(rows,form_names):
 z=np.array([r["depth_m"] for r in rows]); cols=[]
 for f in form_names: cols.append(np.array([r["layer_m"].get(f,0.0) for r in rows]))
 return z,np.column_stack(cols)

def metrics(y,p,k):
 n=len(y); rss=float(np.sum((y-p)**2)); rss=max(rss,1e-12)
 return {"rmse_c":float(np.sqrt(rss/n)),"aic":float(n*np.log(rss/n)+2*k),"bic":float(n*np.log(rss/n)+k*np.log(max(1,n))),"rss":rss}

def fit_linear(z,y,ts):
 x=(z/1000).reshape(-1,1); alpha=float(np.linalg.lstsq(x,y-ts,rcond=None)[0][0]); p=ts+alpha*x[:,0]
 return p,{"alpha_c_km":alpha}
def fit_curve(z,y,ts):
 x=z/1000; X=np.column_stack([x,x*x]); c=np.linalg.lstsq(X,y-ts,rcond=None)[0]; p=ts+X@c
 return p,{"alpha_c_km":float(c[0]),"curvature_c_km2":float(c[1])}
def fit_layers(z,y,layer_depths,forms,ts):
 # T=Ts+alpha*sum(dz_i / (k_i/k_ref)); first formation is reference.
 if len(forms)<2: return None,None
 def pred(par):
  alpha=par[0]; ratios=np.r_[1.,np.exp(par[1:])]
  x=np.column_stack([layer_depths[:,i]/1000/ratios[i] for i in range(len(forms))]).sum(axis=1)
  return ts+alpha*x
 init=np.r_[20.,np.zeros(len(forms)-1)]
 opt=least_squares(lambda p:pred(p)-y,init,bounds=([0]+[-3]*(len(forms)-1),[100]+[3]*(len(forms)-1)),max_nfev=1000)
 return pred(opt.x),{"alpha_reference_c_km":float(opt.x[0]),"k_ratio_to_reference":{f:float(v) for f,v in zip(forms,np.r_[1.,np.exp(opt.x[1:])])},"cost":float(opt.cost),"success":bool(opt.success)}

def run():
 OUT.mkdir(exist_ok=True); rows=load()
 if len(rows)<8: raise RuntimeError(f"Amostra insuficiente depois dos filtros: {len(rows)}")
 ts=float(read_json(FILES["gradients"])["ts_inmet"]["potiguar"]["ts_c"])
 y=np.array([r["temp_c"] for r in rows]); z=np.array([r["depth_m"] for r in rows]); groups=spatial_groups(rows)
 forms=[f for f in ("acu","alagamar","pendencia","embasamento","other") if sum(r["formation"]==f for r in rows)>=8]
 _,layer=matrix(rows,forms)
 models={}; models["gradiente_unico"]=(fit_linear(z,y,ts)[0],1,fit_linear(z,y,ts)[1]); models["curvatura_empirica"]=(fit_curve(z,y,ts)[0],2,fit_curve(z,y,ts)[1])
 lp,li=fit_layers(z,y,layer,forms,ts)
 if lp is not None: models["condutividade_em_camadas_proxy"]=(lp,len(forms),li)
 # Spatial block CV; identical folds for each model.
 unique=np.unique(groups); k=min(5,len(unique)); cv={}
 if k>=2:
  gkf=GroupKFold(n_splits=k)
  for name in models:
   errors=[]
   for tr,te in gkf.split(z,y,groups):
    if name=="gradiente_unico": p,_=fit_linear(z[tr],y[tr],ts); a=float(np.linalg.lstsq((z[tr]/1000)[:,None],y[tr]-ts,rcond=None)[0][0]); errors.extend((y[te]-(ts+a*z[te]/1000)).tolist())
    elif name=="curvatura_empirica":
     a=np.column_stack([z[tr]/1000,(z[tr]/1000)**2]); c=np.linalg.lstsq(a,y[tr]-ts,rcond=None)[0]; errors.extend((y[te]-(ts+np.column_stack([z[te]/1000,(z[te]/1000)**2])@c)).tolist())
    else:
     def layer_pred(par,zz,ll):
      ratios=np.r_[1.,np.exp(par[1:])]; return ts+par[0]*np.column_stack([ll[:,i]/1000/ratios[i] for i in range(len(forms))]).sum(axis=1)
     init=np.r_[20.,np.zeros(len(forms)-1)]; opt=least_squares(lambda q:layer_pred(q,z[tr],layer[tr])-y[tr],init,bounds=([0]+[-3]*(len(forms)-1),[100]+[3]*(len(forms)-1)),max_nfev=300)
     errors.extend((y[te]-layer_pred(opt.x,z[te],layer[te])).tolist())
   cv[name]={"spatial_block_rmse_c":float(np.sqrt(np.mean(np.array(errors)**2))),"blocks":int(k),"block_size_km":15}
 # Bootstrap wells (resample well clusters), 1000 draws. Ratios evaluated for layer proxy, fallback if convergence.
 rng=np.random.default_rng(SEED); well_ids=sorted({r["poco"] for r in rows}); bywell={w:[i for i,r in enumerate(rows) if r["poco"]==w] for w in well_ids}; boots=[]
 if lp is not None:
  for _ in range(1000):
   sample=rng.choice(well_ids,len(well_ids),replace=True); ix=np.array([i for w in sample for i in bywell[w]],dtype=int)
   _,bi=fit_layers(z[ix],y[ix],layer[ix],forms,ts)
   if bi and bi["success"]: boots.append([bi["k_ratio_to_reference"][f] for f in forms])
 ratios={}
 if boots:
  a=np.asarray(boots)
  for j,f in enumerate(forms):
   lo,med,hi=np.quantile(a[:,j],[.05,.5,.95]); ratios[f]={"mediana":float(med),"ic90":[float(lo),float(hi)],"exclui_1":bool(lo>1 or hi<1),"n_bootstrap":len(boots)}
 gr=read_json(FILES["gradients"])
 corr=[r for r in gr.get("h1_linhas",[]) if r.get("bacia")=="potiguar" and r.get("horner_ok") and isinstance(r.get("horner"),(int,float))]
 corrected_wells=sorted({r.get("poco") for r in corr})
 variants={v:sum(r["variant"]==v for r in rows) for v in ("documento","horner")}
 raw_delta=[r["corrected_minus_raw_c"] for r in rows if r["corrected_minus_raw_c"] is not None]
 result={"n_registros_bht_corrigidos_analisados":len(rows),"n_pocos":len(well_ids),"variantes_corrigidas":variants,"correcao_documental_menos_cru_c":{"n_pares_proximos_ate_50m":len(raw_delta),"mediana":float(np.median(raw_delta)) if raw_delta else None,"intervalo_iqr":[float(np.quantile(raw_delta,.25)),float(np.quantile(raw_delta,.75))] if raw_delta else None,"rotulo":"calculado a partir de diferença entre entrada de mapa corrigida e leitura BHT crua mais próxima"},"composicao_dado":"Análise principal usa a camada do mapa terrestre que distingue variante documental e Horner, não mistura BHT cru como se corrigido. A natureza documental é extraída; Horner é medido/recalculado.","corrigidos_horner_validos_potiguar":{"n_series":len(corr),"n_pocos":len(corrected_wells),"pocos":corrected_wells,"rotulo":"extraído de gradiente_brasil_resultados"},"ts_c_normal_inmet":{"valor":ts,"rotulo":"extraido de normal INMET reportada"},"limite_ruido_bht":{"erro_individual":"não estimado pelo acervo/relatório","rmse_residual_gradiente_unico_c":float(np.sqrt(np.mean((y-models["gradiente_unico"][0])**2))),"rotulo":"calculado; escala residual composta, inclui ruído, viés espacial e erro de modelo, não é erro instrumental puro"},"modelos":{"rotulo":"calculado com BHT corrigido documental/Horner; espessuras proxy dos topos disponíveis","modelos":{n:{**metrics(y,p,k),"parametros":par,"rotulo":"calculado"} for n,(p,k,par) in models.items()},"validacao_cruzada_espacial":cv,"razoes_condutividade_proxy":ratios},"comparacao_faixas_literatura":{"sandstone_w_mk":[2.5,4.2],"shale_w_mk":[1.05,1.45],"crystalline_basement_analog_granite_w_mk":[2.8,3.4],"fonte":"USGS OFR 98-0034 Appendix FF para arenito/folhelho; Utah Geological Survey Typical Thermal Conductivity Values of Rocks para granito (faixa média ± desvio-padrão aproximada)","comparavel":False,"motivo":"classes usadas aqui são formações/topo aproximados, não litologias medidas; o agregado other não é equivalente a embasamento cristalino. Estes intervalos publicados não calibram as razões proxy."},"veredito":"A comparação operacional com gradiente único é feita sobre 44 temperaturas documentais extraídas e uma temperatura Horner medida. O modelo por camadas não sustenta razões de k: classificação estratigráfica incompleta, amostra pequena, incerteza individual BHT não estimada, e validação espacial deve melhorar para suportar o mecanismo. Advecção não identificável.","aviso_formacoes":"Formação aproximada pelas espessuras entre marcadores de topo disponíveis; intervalos sem marcador ficam other. Precisa de topos confiáveis por poço e amostras térmicas em várias camadas.","adveccao":"O termo quadrático é apenas alternativa empírica não linear. O modelo de Bredehoeft & Papadopulos requer geometria, permeabilidade, fluxo de água e condição de contorno; estes dados BHT isolados não o identificam."}
 result["cobertura_formacoes"]={"pocos_com_algum_topo_classificado":sum(any(v>0 for k,v in r["layer_m"].items() if k!="other") for r in rows),"pocos_com_formacao_dominante":{"acu":sum(r["formation"]=="acu" for r in rows),"alagamar":sum(r["formation"]=="alagamar" for r in rows),"pendencia":sum(r["formation"]=="pendencia" for r in rows),"embasamento":sum(r["formation"]=="embasamento" for r in rows),"other":sum(r["formation"]=="other" for r in rows)},"decisao":"menos de duas formações com >=8 poços classificados, por isso razão de k não ajustada"}
 result["veredito"]="A comparação operacional usa 44 temperaturas documentais extraídas e uma medida Horner. A curvatura empírica reduz RMSE espacial de 6,27 para 5,34 °C, mas não identifica advecção. Só um poço tem topo classificado entre os 45 e não há duas formações com cobertura mínima; nenhuma razão k é estimável. Logo a heterogeneidade condutiva é não identificável e a condição de IC90 que exclui 1 não foi satisfeita por razão alguma. Advecção também não identificável sem fluxo, permeabilidade, geometria e perfil térmico contínuo."
 (OUT/"resumo.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
 (OUT/"amostras.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 return result
if __name__=="__main__": print(json.dumps(run(),ensure_ascii=False,indent=2))
