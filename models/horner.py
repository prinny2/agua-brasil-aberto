"""BHT das pastas de poço de todas as bacias terrestres: leitura determinística e correção honesta.

Biblioteca (sem E/S de disco): os parsers recebem o texto de uma página e devolvem registros com o trecho lido;
as correções recebem leituras e devolvem a temperatura estática ou o motivo da recusa.

Fontes de temperatura no texto OCR (todas lidas por regex, nada de LLM):
  bht_lido            "BHT = 172 °F @ 1912 m" e o cabeçalho digital (topos.parse_bht), cabeçalho em inglês
                      ("186.0 F @ 2382.0 m"), leituras das planilhas "EXTRAPOLAÇÃO DE TEMPERATURA" (TAC × T);
  t_extrapolada_doc   a temperatura que o próprio documento já extrapolou (nomograma/planilha Petrobras:
                      "TE=167.4 °F a 1469m", "TEMPERATURA EXTRAPOLADA: 201 °F A 2576 m", tabela BHT × Text).

Correções (SCIENTIFIC_FOUNDATIONS H1; _notas-inspecao/rz-thermal.md §3.4–3.5):
  horner_multi        T = a + b·ln((tc+Δt)/Δt) com ≥ 2 leituras na mesma profundidade, Δt distintos, tc conhecido,
                      tendência física (T sobe com Δt, b < 0) e a ≥ max(T). Recusa com motivo:
                        armadilha_agp  BHT idêntico em Δt diferentes (cópia do valor, não medida)
                        invertido      T cai com Δt (ou intercepto abaixo da maior leitura)
  harrison_1983       correção empírica publicada, só para comparação ("corrigido-empírico"):
                      ΔT(°C) = −16.512 + 0.0183·z − 0.00000234·z² (z em m), Harrison et al. (1983) na forma
                      redefinida por Blackwell & Richards e citada por Crowell & Gosnold (2011, GRC Transactions 35,
                      "Correcting Bottom-Hole Temperatures in the Denver Basin"). Calibrada nos EUA (Oklahoma),
                      não no Brasil; aplicada só entre 1.000 e 3.500 m.
  CIRCULARES (só na tabela de comparação do H1, nunca como resultado):
    horner_single_assumido  inclinação de Horner ASSUMIDA (12 °C por unidade de ln, o +12 do ResonAnza)
    aditivo_resonanza       ΔT = min(0,005·z + 1,2; 45) (constantes sem fonte)
"""
from __future__ import annotations

import math
import re
import unicodedata

import numpy as np

# ---------------------------------------------------------------- números e unidades
NUM_BR = re.compile(r"[+-]?\d{1,2}(?:\.\d{3})+(?:,\d+)?|[+-]?\d+(?:[.,]\d+)?")


def num(s: str | None) -> float | None:
    """'1.067,0' -> 1067.0 ; '242,0' -> 242.0 ; '12.5' -> 12.5 ; '2581+3' (OCR de 2581,3) -> 2581.3"""
    if s is None:
        return None
    t = s.strip().replace(" ", "").replace("−", "-")
    t = re.sub(r"^(\d{3,4})\+(\d)$", r"\1.\2", t)
    if re.fullmatch(r"[+-]?\d{1,2}(?:\.\d{3})+(?:,\d+)?", t):
        t = t.replace(".", "").replace(",", ".")
    else:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def horas(s: str) -> float | None:
    """'5:45' -> 5.75 h (hh:mm) ; '16.20' / '16,20' -> 16.2 h (decimal)."""
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", s)
    if m:
        mm = int(m.group(2))
        return None if mm >= 60 else int(m.group(1)) + mm / 60.0
    m = re.fullmatch(r"\d{1,2}[.,]\d{1,2}", s)
    return num(s) if m else None


def f_para_c(t: float) -> float:
    return (t - 32.0) * 5.0 / 9.0


def para_c(t: float, u: str) -> float:
    return f_para_c(t) if u.upper() == "F" else t


def faixa_ok(t: float, u: str) -> bool:
    return (70 <= t <= 450) if u.upper() == "F" else (20 <= t <= 230)


def sem_acento(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


# ---------------------------------------------------------------- nomes de poço (todas as UF)
UFS = "RN|CE|BA|SE|AL|ES|MA|PI|PA|AM|AC|MT|MS|PR|SC|SP|GO|TO|RR|PB|PE|MG|RJ|AP|RO|RS"
POCO_RE = re.compile(r"\b([1-9])\s?-\s?([A-Z]{1,6})\s?-\s?(\d{1,4})\s?([A-Z]{0,3})\s?-\s?(" + UFS + r")(S?)\b")


def norm_poco(m) -> str:
    g = m.groups() if hasattr(m, "groups") else m
    return f"{g[0]}-{g[1]}-{int(g[2])}{g[3]}-{g[4]}{g[5] if len(g) > 5 else ''}"


def norm_nome(nome: str) -> str:
    m = POCO_RE.search(nome.upper())
    return norm_poco(m) if m else nome.upper()


def maritimo(nome: str) -> bool:
    """Convenção ANP/Petrobras: UF seguida de S (RNS, SES, ESS, ALS, BAS, CES) no fim do nome ou como sigla
    do campo ('1-RNS-12-RN') = poço no mar."""
    m = POCO_RE.search(nome.upper())
    return bool(m and (m.group(6) or m.group(2) in {u + "S" for u in UFS.split("|")}))


def direcional(nome: str) -> bool:
    """Sufixo D (ou DA, DB...) no número = poço direcional: profundidade medida ≠ vertical."""
    m = POCO_RE.search(nome.upper())
    return bool(m and m.group(4).startswith("D"))


def poco_da_pagina(pagina: str, pasta: str, anterior: str) -> str:
    """Poço a que a página se refere. Sem nome na página, fica o poço da pasta.
    O da página anterior não segue: uma menção no começo do PDF não manda o resto
    para outro poço. `anterior` permanece na assinatura para quem já chama assim."""
    from collections import Counter
    del anterior
    cont = Counter()
    for linha in pagina.splitlines():
        if "CORREL" in linha.upper():
            continue
        for m in POCO_RE.finditer(linha.upper()):
            cont[norm_poco(m)] += 1
    if not cont:
        return pasta
    if cont.get(pasta, 0) >= max(cont.values()) / 2:
        return pasta
    top, n = cont.most_common(1)[0]
    return top if n >= 2 else pasta


# ---------------------------------------------------------------- contexto da corrida (janela de texto)
CORRIDA_RE = re.compile(r"(?:(?P<n1>\d)\s*[ªaº°]?\s*(?:DESCIDA|CORRIDA|RUN))|(?:(?:CORRIDA|DESCIDA|RUN)\s*(?:N[º°O.]*\s*)?(?P<n2>\d))|(?:Perfilag\w*\s*:?\s*(?P<n3>[FIT]\s?-\s?\d))", re.I)
DATA_RE = re.compile(r"\b(\d{1,2})\s?[/.-]\s?(\d{1,2})\s?[/.-]\s?((?:19|20)?\d{2})\b")
LAMA_RE = re.compile(r"(?:TEMP(?:ERATURA)?\.?\s*(?:DA\s+)?LAMA|MUD\s+TEMP\w*|TEMP\.?\s+(?:DO\s+)?FLUIDO)\s*[:=]?\s*(?P<t>\d{2,3}(?:[.,]\d)?)\s*[°º]?\s*(?P<u>[FC])\b", re.I)
DT_PT = re.compile(r"(?P<h>\d{1,3}(?:[.,:]\d{1,2})?)\s*(?:h|hs|horas|hr|hrs)\b[^|\n]{0,30}?(?:ap[óo]s|sem|desde|since)\s+(?:a\s+)?(?:parada\s+d[ae]\s+)?circ", re.I)
TC_PT = re.compile(r"(?:T[PFE]\.?\s*CIRC\.?\s*[:.]?|tempo\s+de\s+circula[çc][ãa]o\s*[:=]?|circulou(?:-se)?\s+(?:por|durante)|circula[çc][ãa]o\s+(?:de|por|durante))\s*(?P<h>\d{1,2}(?:[.,:]\d{1,2})?)\s*(?:h|hs|horas|hr)\b", re.I)


def contexto(janela: str) -> dict:
    out = {}
    mc = CORRIDA_RE.search(janela)
    if mc:
        out["corrida"] = re.sub(r"\s", "", mc.group("n1") or mc.group("n2") or mc.group("n3"))
    md = DATA_RE.search(janela)
    if md:
        a = md.group(3)
        a = int(a) + (1900 if len(a) == 2 and int(a) > 30 else 2000 if len(a) == 2 else 0)
        if 1 <= int(md.group(1)) <= 31 and 1 <= int(md.group(2)) <= 12 and 1950 <= a <= 2026:
            out["data_perfil"] = f"{a:04d}-{int(md.group(2)):02d}-{int(md.group(1)):02d}"
    ml = LAMA_RE.search(janela)
    if ml:
        t = num(ml.group("t"))
        if t and 40 <= t <= 300:
            out["t_lama_c"] = round(para_c(t, ml.group("u")), 2)
    mh = DT_PT.search(janela)
    if mh:
        out["dt_h"] = horas(mh.group("h")) if ":" in mh.group("h") else num(mh.group("h"))
    mt = TC_PT.search(janela)
    if mt:
        out["tc_h"] = horas(mt.group("h")) if ":" in mt.group("h") else num(mt.group("h"))
    return out


# ---------------------------------------------------------------- planilha "EXTRAPOLAÇÃO DE TEMPERATURA"
CAB_EXT = re.compile(r"EXTRAPOLA[ÇC][ÃA]O\s+DE\s+[TI]EMPERATURA\s*\n", re.I)
TC_EXT = re.compile(r"T[PFE]\.?\s*CIRC\.?\s*[:.]?\s*(?P<h>\d{1,2}[.,:]\d{1,2})\s*h", re.I)
TE_EXT = re.compile(r"(?:^|[\s\[|])[TI1l\[]?[EÉ]\s*[=-]\s*(?P<t>\d{2,3}[.,]\d)\s*[°o]?\s*(?P<u>[FCГP])?\S{0,1}\s*a\s*(?P<z>\d{3,4}(?:[.,]\d)?)\s*[mMмнH]", re.I)
GG_EXT = re.compile(r"[GCI]{1,2}[GC]?\s*[=-]\s*(?P<g>[0-9B]\s?[.,]\s?[0-9B]{3,4})\s*[°o]?\s*F\s*/\s*[mMA]", re.I)
COL_T = re.compile(r"^[TI1l][.,]\s*[°o]?\s*F\b", re.I | re.M)
FIM_EXT = re.compile(r"[IL]n\s*\(", re.I)
TOK_DT = re.compile(r"^\d{1,2}:\d{2}$|^\d{1,2}[.,]\d{2}$")
TOK_T = re.compile(r"^\d{2,3}[.,]\d$")
TOK_EIXO = re.compile(r"^[~\-]?\d{2,3}$")


def parse_planilha_extrapolacao(bloco: str) -> dict | None:
    """Planilha impressa da Petrobras (anos 1990): TP. CIRC., pares (TAC, T) e TE = temperatura extrapolada.

    Devolve {tc_h, pares:[(dt_h, t_F)], te_f, te_z, perfilagem, gg_f_m, motivo} ou None se não for a planilha.
    Pares só quando o número de Δt e de T lidos bate; token de temperatura ilegível invalida a série."""
    bloco = bloco.replace("฿", "B").replace("Đ", "0")   # sósias de B e 0 que o OCR põe nas planilhas
    fim = FIM_EXT.search(bloco)
    if fim:
        bloco = bloco[:fim.start()]
    mte = TE_EXT.search(bloco)
    mtc = TC_EXT.search(bloco)
    if not mte and not mtc:
        return None
    out = {"tc_h": horas(mtc.group("h")) if mtc else None, "pares": [], "te_f": None, "te_z": None,
           "perfilagem": None, "gg_f_m": None, "motivo": None, "trecho": bloco.strip()[:500]}
    mp = re.search(r"Perfilag\w*\s*:?\s*(?P<p>[FIT1l]\s?-\s?\d)", bloco, re.I)
    if mp:
        out["perfilagem"] = re.sub(r"\s", "", mp.group("p")).upper().replace("L", "I").replace("1-", "I-")
    if mte:
        u = (mte.group("u") or "F").upper()
        u = "C" if u == "C" else "F"
        out["te_f"], out["te_z"], out["te_u"] = num(mte.group("t")), num(mte.group("z")), u
        out["te_txt"] = mte.group(0).strip()
    mg = GG_EXT.search(bloco)
    if mg:
        g = num(mg.group("g").replace("B", "0").replace(" ", ""))
        if g and 0.005 < g < 0.2:
            out["gg_f_m"] = g
    # pares (Δt, T) entre o cabeçalho da coluna de temperatura e o primeiro rótulo de eixo (inteiro)
    mc = COL_T.search(bloco)
    if not mc:
        out["motivo"] = "sem_cabecalho_das_colunas"
        return out
    fim_dados = mte.start() if mte and mte.start() > mc.end() else len(bloco)
    dts, ts = [], []
    for tok in bloco[mc.end():fim_dados].split("\n"):
        tok = tok.strip().strip("|[]~").strip()
        tok = re.sub(r"^(\d{1,3}[.,:])\s+([\dB])$", r"\1\2", tok)   # "148. B" -> "148.B"
        if not tok:
            continue
        if re.fullmatch(r"[\dB]{1,3}[.,:][\dB]{1,2}", tok) and "B" in tok:
            tok = tok.replace("B", "0")            # OCR troca 0 por B nas planilhas impressas
            out.setdefault("flags", []).append("ocr_B_lido_como_0")
        if TOK_EIXO.match(tok):
            break
        if TOK_DT.match(tok):
            h = horas(tok)
            if h is None or not (0.25 <= h <= 200):
                out["motivo"] = "dt_ilegivel"
                return out
            dts.append(h)
        elif TOK_T.match(tok):
            t = num(tok)
            if not (70 <= t <= 450):
                out["motivo"] = "t_fora_da_faixa"
                return out
            ts.append(t)
        elif re.match(r"^\d{1,3}\s?[.,:]\s?\S{1,3}$", tok):
            out["motivo"] = "ocr_ilegivel"       # "164.₴", "9:3B": número estragado no meio da série
            return out
    if not ts:
        out["motivo"] = "sem_leituras"
    elif len(dts) != len(ts):
        out["motivo"] = "pares_incompletos"
    else:
        out["pares"] = list(zip(dts, ts))
    return out


# ---------------------------------------------------------------- frases "temperatura extrapolada"
_T = r"(?P<t>\d{2,3}(?:[.,]\d{1,2})?)"
_U = r"\s*(?:-\s*0|[°º0o*])?\s*(?P<u>[FC])?\b"
_Z = r"(?P<z>\d\.\d{3}(?:,\d+)?|\d{3,4}(?:[.,+]\d{1,2})?)\s*(?:M|MTS|METROS)\b"
EXTRAP_TZ = re.compile(r"TEMPERATURA\s+(?:EXTRAPOLADA|EST[AÁ]TICA)\s*(?:\(TE\))?\s*[:=.]?\s*(?:DE\s+|FOI\s+DE\s+|[ÉE]\s+DE\s+|IGUAL\s+A\s+)?" + _T + _U + r"[^\n\d]{0,4}?\s*(?:A|À|@|EM|¿|\(|NA\s+PROF\w*\s+DE)\s*" + _Z, re.I)
EXTRAP_ZT = re.compile(r"TEMPERATURA\s+EXTRAPOLADA\s+(?:A|À|@|EM|PARA)\s*" + _Z + r"\s*(?:FOI\s+DE|ATINGIU|[ÉE]\s+(?:DE|IGUAL\s+A)|=|:)\s*" + _T + _U, re.I)
EXTRAP_ROT = re.compile(r"TEMPERATURA\s+EXTRAPOLADA\s*[:;.]?\s*\n", re.I)
# nomograma preenchido à mão: o rótulo numa linha, "143 | PF | A 1467" nas linhas seguintes (exige o "A" da profundidade)
NOMO = re.compile(r"^[\s|^•*~]*(?P<t>\d{2,3}(?:[.,]\d)?)\s*(?:[°º*]\s*)?(?P<u>P?F|OF|F|C)?\s*(?:\|\s*(?:[°º]?\s*[PO]?F)\s*)?\|?\s*(?:A|À|а|@)\s*\|?\s*(?P<z>\d\.\d{3}(?:,\d)?|\d{3,4}(?:[.,]\d)?)(?![\d])")
TAB_TEXT = re.compile(r"BHT\s*\(\s*[°O0D]?F\s*\)[^\n]{0,30}\n?[^\n]{0,6}Text", re.I)


def parse_extrapolada(pagina: str) -> list[dict]:
    """Temperaturas já extrapoladas pelo documento (nomograma/planilha), com profundidade explícita."""
    out = []
    for rx, forma in ((EXTRAP_TZ, "t_a_z"), (EXTRAP_ZT, "z_t")):
        for m in rx.finditer(pagina):
            t, z = num(m.group("t")), num(m.group("z"))
            u = (m.group("u") or "").upper()
            flags = []
            if not u:
                u, flags = "F", ["unidade_presumida_F"]
            if t is None or z is None or not faixa_ok(t, u) or not (100 <= z <= 6500):
                continue
            out.append({"tipo": "t_extrapolada_doc", "t_lido": t, "unidade": u, "t_c": round(para_c(t, u), 2),
                        "prof_m": z, "metodo": "frase_extrapolada_" + forma, "flags": flags,
                        "trecho": m.group(0).replace("\n", " | ").strip()})
    for m in EXTRAP_ROT.finditer(pagina):
        janela = " | ".join(pagina[m.end():m.end() + 160].split("\n")[:5])
        n = NOMO.search(janela)
        if not n:
            continue
        t, z = num(n.group("t")), num(n.group("z"))
        u = "C" if (n.group("u") or "") == "C" else "F"
        flags = [] if n.group("u") else ["unidade_presumida_F"]
        if t is None or z is None or not faixa_ok(t, u) or not (100 <= z <= 6500):
            continue
        out.append({"tipo": "t_extrapolada_doc", "t_lido": t, "unidade": u, "t_c": round(para_c(t, u), 2),
                    "prof_m": z, "metodo": "nomograma_manuscrito", "flags": flags,
                    "trecho": ("TEMPERATURA EXTRAPOLADA: | " + janela[:n.end()]).strip()})
    return out


def parse_tabela_text(pagina: str) -> list[dict]:
    """Tabela 'Prof. (m) | BHT (°F) | Text. (°F) | G.G.' dos RFP da Amazônia: z, BHT lido e T extrapolada."""
    out = []
    m = TAB_TEXT.search(pagina)
    if not m:
        return out
    ini = max(0, m.start() - 80)
    linhas = [l.strip(" |:") for l in pagina[ini:m.end() + 400].split("\n")]
    toks = []
    for l in linhas:
        for p in re.split(r"\s*\|\s*|\s{2,}", l):
            p = p.strip()
            if re.fullmatch(r"\d{3,4}(?:[.,]\d)?|\d{2,3}(?:[.,]\d{1,2})?", p):
                toks.append(p)
    i = 0
    while i + 2 < len(toks):
        z, b, x = num(toks[i]), num(toks[i + 1]), num(toks[i + 2])
        if z and 300 <= z <= 6500 and b and x and 70 <= b <= x <= 450 and x - b <= 60:
            tr = f"{toks[i]} | {toks[i + 1]} | {toks[i + 2]}"
            out.append({"tipo": "bht_lido", "t_lido": b, "unidade": "F", "t_c": round(f_para_c(b), 2), "prof_m": z,
                        "metodo": "tabela_bht_text", "flags": ["unidade_do_cabecalho"], "trecho": tr})
            out.append({"tipo": "t_extrapolada_doc", "t_lido": x, "unidade": "F", "t_c": round(f_para_c(x), 2),
                        "prof_m": z, "metodo": "tabela_bht_text", "flags": ["unidade_do_cabecalho"], "trecho": tr})
            i += 3
        else:
            i += 1
    return out


# ---------------------------------------------------------------- cabeçalho de perfil em inglês
EN_TZ = re.compile(r"(?P<t>\d{2,3}(?:\.\d)?)\s*(?:deg)?\s*(?P<u>[FC])\s*@\s*(?P<z>\d{3,4}(?:\.\d{1,2})?)\s*m\b")
EN_ROT = re.compile(r"Rm\s*@\s*BHT\s*\n\s*Time\s+Since\s+Circ", re.I)
EN_RMBHT = re.compile(r"@\s*\d{2,3}(?:\.\d)?\s*(?:deg)?\s*F\s*\n\s*(?P<h>\d{1,2}:\d{2})\s*h\b")


def parse_cabecalho_en(pagina: str) -> list[dict]:
    """'Max. Rec. Temp.' → '186.0 F @ 2382.0 m'. Δt só quando a ordem dos rótulos é 'Rm @ BHT' seguido de
    'Time Since Circ.' e o primeiro 'hh:mm h' vem logo após o valor de Rm @ BHT (mesma ordem nos valores)."""
    if not re.search(r"Max\.?\s*Rec", pagina, re.I):
        return []
    out = []
    dt = None
    if EN_ROT.search(pagina):
        mh = EN_RMBHT.search(pagina)
        if mh:
            dt = horas(mh.group("h"))
    for m in EN_TZ.finditer(pagina):
        t, z, u = float(m.group("t")), float(m.group("z")), m.group("u").upper()
        if not faixa_ok(t, u) or not (100 <= z <= 6500):
            continue
        r = {"tipo": "bht_lido", "t_lido": t, "unidade": u, "t_c": round(para_c(t, u), 2), "prof_m": z,
             "metodo": "cabecalho_en", "flags": [], "trecho": m.group(0)}
        if dt:
            r["dt_h"], r["flags"] = dt, ["dt_pela_ordem_dos_rotulos"]
        out.append(r)
    return out


# ---------------------------------------------------------------- correções
def horner_multi(leituras: list[dict], tol_f: float = 0.0) -> dict:
    """Horner com várias corridas: T_i = a + b·ln((tc+Δt_i)/Δt_i); temperatura estática = a (x → 0).

    leituras: [{"t_c", "dt_h", "tc_h"}], todas na mesma profundidade. Devolve {"ok", "t_c"|"motivo", ...}."""
    ok = [r for r in leituras if r.get("dt_h") and r.get("tc_h") and r["dt_h"] > 0 and r["tc_h"] > 0]
    if len(ok) < 2:
        return {"ok": False, "motivo": "menos_de_2_leituras_com_tempos"}
    if len({round(r["dt_h"], 3) for r in ok}) < 2:
        return {"ok": False, "motivo": "dt_unico"}
    ok = sorted(ok, key=lambda r: r["dt_h"])
    ts = [r["t_c"] for r in ok]
    if len({round(t, 2) for t in ts}) == 1:
        return {"ok": False, "motivo": "armadilha_agp", "detalhe": "BHT idêntico em Δt diferentes: cópia, não medida"}
    if any(b < a - tol_f for a, b in zip(ts, ts[1:])):
        return {"ok": False, "motivo": "invertido", "detalhe": "T cai com Δt maior (resfria com o tempo)"}
    x = np.array([math.log((r["tc_h"] + r["dt_h"]) / r["dt_h"]) for r in ok])
    y = np.array(ts)
    b, a = np.polyfit(x, y, 1)
    if b >= 0 or a < y.max():
        return {"ok": False, "motivo": "invertido", "detalhe": "inclinação ≥ 0 ou intercepto abaixo da maior leitura"}
    res = y - (a + b * x)
    return {"ok": True, "t_c": float(a), "inclinacao_c_por_ln": float(b), "n": len(ok),
            "residuo_max_c": float(np.abs(res).max()), "graus_de_liberdade": len(ok) - 2,
            "delta_c": float(a - y.max())}


def harrison_1983(z_m: float) -> float | None:
    """ΔT empírico de Harrison et al. (1983) (forma de Blackwell & Richards, citada por Crowell & Gosnold 2011).
    Só entre 1.000 e 3.500 m; fora disso None."""
    if not (1000.0 <= z_m <= 3500.0):
        return None
    return -16.512 + 0.0183 * z_m - 0.00000234 * z_m * z_m


SLOPE_ASSUMIDO_RESONANZA = 12.0   # °C por unidade de ln. CIRCULAR: só na tabela de comparação do H1.


def horner_single_assumido(bht_c: float, tc_h: float, dt_h: float) -> float:
    """Horner de uma leitura só com inclinação ASSUMIDA (o '+12' do ResonAnza). CIRCULAR, nunca resultado."""
    return bht_c + min(SLOPE_ASSUMIDO_RESONANZA * math.log((tc_h + dt_h) / dt_h), 45.0)


def aditivo_resonanza(bht_c: float, z_m: float) -> float:
    """ΔT = min(0,005·z + 1,2; 45): constantes sem fonte do ResonAnza. Só comparação."""
    return bht_c + min(0.005 * z_m + 1.2, 45.0)


# Variantes que podem virar resultado (gradiente, mapa, ranking). As circulares não estão aqui.
VARIANTES_RESULTADO = ("cru", "horner", "documento", "melhor", "empirico")
VARIANTES_CIRCULARES = ("horner_single_assumido", "aditivo_resonanza")


# ---------------------------------------------------------------- ajuste e bootstrap sobre poços
def ajuste(z_m, t_c):
    z = np.asarray(z_m, dtype=float) / 1000.0
    t = np.asarray(t_c, dtype=float)
    a, b = np.polyfit(z, t, 1)
    return float(a), float(b)


def bootstrap_pocos(pontos: list[dict], n: int = 2000, seed: int = 7):
    """pontos: [{"poco", "z_m", "t_c"}]. Reamostra POÇOS com reposição (não pontos)."""
    from collections import defaultdict
    rng = np.random.default_rng(seed)
    por = defaultdict(list)
    for p in pontos:
        por[p["poco"]].append(p)
    nomes = list(por)
    al, be = [], []
    for _ in range(n):
        am = [p for k in rng.choice(nomes, len(nomes)) for p in por[k]]
        zs = [p["z_m"] for p in am]
        if len({round(z, -1) for z in zs}) < 3 or (max(zs) - min(zs)) < 300:
            continue
        a, b = ajuste(zs, [p["t_c"] for p in am])
        al.append(a)
        be.append(b)
    return np.array(al), np.array(be)


def resumo(v) -> dict | None:
    v = np.asarray(v)
    if v.size < 50:
        return None
    return {"mediana": round(float(np.median(v)), 2),
            "ic95": [round(float(np.percentile(v, 2.5)), 2), round(float(np.percentile(v, 97.5)), 2)]}


def veredito_gate1(ic95) -> str:
    """Regra do protocolo Gate 1 (scripts/gate1_gradiente.py:77-88): IC inferior ≥ 30 sustenta; superior < 25 pivota."""
    if not ic95:
        return "sem_dados"
    lo, hi = ic95
    if lo >= 30:
        return "sustenta"
    if hi < 25:
        return "pivota"
    return "marginal"


def classe_h4(g: float | None) -> str | None:
    """Classes do ResonAnza (process.py:177-200), sobre o gradiente: ≥40 excepcional, ≥30 alto, ≥20 médio."""
    if g is None:
        return None
    return "excepcional" if g >= 40 else "alto" if g >= 30 else "medio" if g >= 20 else "baixo"
