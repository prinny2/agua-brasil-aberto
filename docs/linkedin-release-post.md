# LinkedIn Post Draft v4 — 24/12/2026 (ResonAnza · Open Water Science & Engineering Release)

Purpose: Public water interest + maximum technical/scientific credibility for international engineering/geoscience roles, researchers, and serious ResonAnza partners.
Zero emojis. Zero em-dashes. No bitter company jab. Audited Dec 24, 2026 numbers from resonanza.db and ~/Orquestra.
Put links (GitHub repo + Zenodo DOI + resonanza.com.br + lab) in the FIRST COMMENT and attach a high-res Brazil basin map or 4-slide PDF.
Status: DRAFT — DO NOT PUBLISH WITHOUT EXPLICIT APPROVAL.

---

## English

I am opening the audited studies, derived datasets, and reproducible modeling code we built at ResonAnza on Brazil's groundwater and onshore basins.

For the past few months I worked on a simple problem: Brazil has decades of public subsurface data, but almost none of it is readable as one system. Oil wells live in ANP. Water wells live in SIAGAS. Lab sheets sit inside scanned PDFs from the 1980s. Regional groundwater trends sit in NASA/GFZ satellite gravity grids.

So I built the extraction, auditing, and modeling pipelines to put them together across 20 onshore basins and 19 states, from Potiguar, Reconcavo, Sergipe, Alagoas, and Espirito Santo to Solimoes, Amazonas, Parnaiba, Parana, Sao Francisco, Marajo, and groundwater monitoring gaps in Para.

What is going into the open release (AGPL-3.0 for code, CC BY-SA 4.0 for datasets and studies):

- Nationwide screening across 31,363 ANP oil wells and 157,282 SIAGAS water wells. 1,303 abandoned or injection oil wells sit within 1 km of a registered freshwater well (about 830 under strict filters, half in Sergipe). Proximity is triage, not proof of contamination; confirming risk requires casing, cement, depth, and water sampling.
- Document extraction and hydrochemistry audit across 8,099 indexed well PDFs, 8,134 profiles, and 17,856 extracted water analysis rows. Out of thousands of legacy water reports read, 485 pass a 5% ion balance check, and 234 of those close within 0.1%, pointing to sodium calculated by difference rather than measured.
- Potiguar Basin and Acu aquifer modeling: 67 of 447 wells with documented casing record data below the Acu top, paired with a 22,232-point subsurface model under spatially blocked cross-validation across 451 wells (24 m median error within 10 km, rising to 55-70 m at 15-30 km and ~180 m beyond 30 km; 90% intervals covering 88.5% of wells, with weak margins like southern Apodi flagged explicitly).
- Regional context: GRACE/G3P satellite recalculation over Urucuia (-36 +/- 16 km3 between 2002 and 2023, mostly in a 2012 to 2017 step, at ~300 km regional scale) and public monitoring gaps in Para, including a federal RIMAS station planned for Paragominas in 2012 that was never installed.

Open science does not mean giving away the business. Unfiled hardware prototypes, confidential client work, and our internal operational engine (Orquestra) stay private. What belongs in public view is the verifiable evidence on Brazil's water, along with the exact scripts, denominators, and error bars so any researcher, engineer, journalist, or regulator can reproduce or challenge every number.

If you work in hydrogeology, environmental data engineering, OCR/document intelligence, or scientific computing and want to inspect the datasets or build on them, the repo is open.

Merry Christmas to everyone working on hard data problems.

Links to the GitHub repository, maps, and lab notes in the first comment.

### First Comment (English)
Open repository (code, datasets, studies, limits): https://github.com/prinny2/agua-brasil-aberto
Interactive State & Basin Explorer: https://prinny2.github.io/agua-brasil-aberto/
Interactive maps and methods: https://resonanza.com.br
Lab notes and benchmarks: https://prinny2.github.io/lab.html

---

## Português

Estou abrindo os estudos auditados, as bases derivadas e o código reprodutível de modelagem que construí na ResonAnza sobre água subterrânea e bacias terrestres no Brasil.

Nos últimos meses trabalhei num problema direto: o Brasil tem décadas de dados públicos de subsolo, mas quase nada disso pode ser lido como um sistema só. Poços de petróleo ficam na ANP. Poços de água ficam no SIAGAS. Laudos químicos estão presos em PDFs escaneados dos anos 1980. Tendências regionais ficam em grades gravitacionais de satélite da NASA e do GFZ.

Construí os pipelines de extração, auditoria e modelagem para cruzar tudo isso em 20 bacias terrestres e 19 estados, de Potiguar, Recôncavo, Sergipe, Alagoas e Espírito Santo até Solimões, Amazonas, Parnaíba, Paraná, São Francisco, Marajó e lacunas de monitoramento hídrico no Pará.

O que entra na abertura pública (AGPL-3.0 para código, CC BY-SA 4.0 para dados e estudos):

- Triagem nacional cruzando 31.363 poços da ANP e 157.282 poços de água do SIAGAS. 1.303 poços de petróleo abandonados ou de injeção ficam a até 1 km de um poço de água doce cadastrado (cerca de 830 sob filtro rigoroso, metade em Sergipe). Proximidade é triagem, não prova de contaminação; confirmar risco exige revestimento, cimento, profundidade e coleta de água.
- Extração documental e auditoria hidrogeoquímica em 8.099 PDFs indexados, 8.134 perfis e 17.856 linhas de análise de água. Entre milhares de laudos antigos lidos, 485 passam no balanço iônico de 5%, e 234 desses fecham dentro de 0,1%, indício forte de sódio calculado por diferença, não medido.
- Modelagem da Bacia Potiguar e do aquífero Açu: 67 de 447 poços com revestimento documentado registram dado abaixo do topo do Açu, junto com um modelo de 22.232 pontos em validação cruzada espacial sobre 451 poços (erro mediano de 24 m a até 10 km, subindo para 55-70 m entre 15 e 30 km e ~180 m além de 30 km; intervalos de 90% cobrindo 88,5% dos poços, com bordas fracas como o sul de Apodi marcadas às claras).
- Contexto regional: recálculo independente de satélite GRACE/G3P no Urucuia (-36 +/- 16 km3 entre 2002 e 2023, concentrados entre 2012 e 2017, escala regional de ~300 km) e lacunas públicas no Pará, incluindo uma estação federal RIMAS prevista para Paragominas em 2012 e nunca instalada.

Ciência aberta não significa abrir mão do negócio. Protótipos de hardware sem depósito, trabalho confidencial e o nosso motor interno (Orquestra) continuam privados. O que vai a público é a evidência verificável sobre a água do Brasil, com scripts, denominadores e margens de erro para qualquer pesquisador, engenheiro, jornalista ou órgão público reproduzir ou contestar cada número.

Se você trabalha com hidrogeologia, engenharia de dados ambientais, OCR/documentos ou computação científica e quiser inspecionar ou construir em cima das bases, o repositório está aberto.

Feliz Natal para quem passa o ano resolvendo problema difícil com dado real.

Links do repositório, mapas e notas de laboratório no primeiro comentário.

### Primeiro Comentário (Português)
Repositório aberto (código, dados, estudos, limites): https://github.com/prinny2/agua-brasil-aberto
Explorador interativo por Estado e Bacia: https://prinny2.github.io/agua-brasil-aberto/
Mapas e método: https://resonanza.com.br
Laboratório e benchmarks: https://prinny2.github.io/lab.html
