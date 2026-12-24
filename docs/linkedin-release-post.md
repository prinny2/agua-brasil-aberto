# LinkedIn Announcement Draft — Brazil Open Subsurface Water Atlas (24/12/2026)

Zero emojis. Zero em-dashes. Plain human voice. All numbers verified across processing stages.
Attach image: `figures/brazil-onshore-water-screening-map.png` OR `figures/para-barcarena-groundwater-public-data.png` (or 2-slide carousel with `figures/engineering-architecture-and-benchmarks.png`).
Put all URLs in the FIRST COMMENT (not the post body).
Status: DRAFT — DO NOT PUBLISH WITHOUT EXPLICIT APPROVAL.

---

## English

Brazil already has decades of public water and subsurface data. It is just trapped across scanned 1980s PDFs, incompatible agency databases, and disconnected formats.

Over the past months, as founder of ResonAnza, I built the scientific data infrastructure to bring those public records into one place—and today I am releasing it as a public, bilingual research atlas: the Brazil Open Subsurface Water Atlas.

It is organized into two paths so both geoscientists and engineers can inspect the work:

1. Explore the Science: an interactive clustered national map with radius queries and CSV field exports, regional research pages for Barcarena/Para and Potiguar/Acu, and nine open research areas covering ANP oil wells (31,363), SIAGAS water wells (157,282), legacy hydrochemistry, 3D aquifer modeling, thermal gradients (1,858 BHT across 14 basins), and NASA/GFZ GRACE satellite gravity (-36 +/- 16 km3 in Urucuia at ~300 km regional scale).

2. Explore the Engineering: nine paired engineering case studies documenting the original data, challenges, hybrid Mac + Azure architecture (74,201 files / 286.6 GB SHA-256 verified on Azure Brazil South ZRS, zero open inbound ports), OCR benchmarks (Mac Vision vs. Azure Document Intelligence hitting 92.4% union recall across 502 truth values), stoichiometric meq/L verification gates, and 121 automated macOS test suites.

Every stage is reported honestly rather than lumped together:
- 52,701 historical ANP PDFs inventoried (8,099 indexed with extracted records; 377 of 729 OCR review candidates accepted with 360 proven by meq/L stoichiometry, 352 still queued).
- 1,526 released ANP x SIAGAS spatial screening rows across 44 basins and 26 states (1,303 abandoned or injection wells within 1 km of freshwater, ~830 under stricter filters). Proximity is triage only, never proof of contamination.
- 451 wells in the Potiguar Acu 3D model under spatially blocked cross-validation (24 m median top error within 10 km, rising to 55-70 m at 15-30 km and ~180 m beyond 30 km; 90% intervals covering 88.5%).
- In Para (3,313 SIAGAS wells across 131 municipalities), 51% of Barcarena's 76 public wells do not even list an aquifer in the national catalog, and a federal RIMAS monitoring station planned for Paragominas in 2012 was never installed.

Our internal Orquestra engine, unfiled hardware prototypes, and private commercial work remain strictly closed. Everything built from public records goes out under AGPL-3.0 (code) and CC BY-SA 4.0 (datasets and studies), with automated verification and privacy/IP audit scripts anyone can run.

Merry Christmas to everyone building verifiable software and science from real-world data.

Links to the interactive Atlas, Engineering Case Studies, Portfolio, and GitHub repository in the first comment.

### First Comment (English)
Explore the Science (Interactive Atlas & Map): https://prinny2.github.io/agua-brasil-aberto/
Explore the Engineering (Architecture & 9 Case Studies): https://prinny2.github.io/agua-brasil-aberto/docs/engineering.html
For Technology Recruiters (90-Second Capability Index): https://prinny2.github.io/agua-brasil-aberto/docs/recruiters.html
Barcarena & Para Regional Page: https://prinny2.github.io/agua-brasil-aberto/docs/barcarena.html
Potiguar & Acu Regional Page: https://prinny2.github.io/agua-brasil-aberto/docs/potiguar.html
GitHub Repository (AGPL-3.0 / CC BY-SA 4.0): https://github.com/prinny2/agua-brasil-aberto
Portfolio: https://prinny2.github.io/

---

## Português

O Brasil já tem décadas de dados públicos sobre água e subsolo. O problema é que essa informação fica espalhada em PDFs escaneados dos anos 1980, bancos de órgãos diferentes e formatos incompatíveis.

Nos últimos meses, como fundador da ResonAnza, construí a infraestrutura científica e de dados para reunir esses registros públicos — e hoje abro tudo como um atlas público e bilíngue: o Brazil Open Subsurface Water Atlas (Água Brasil Aberto).

Ele tem dois caminhos complementares, para especialistas em geociências e recrutadores/engenheiros de software:

1. Explorar a Ciência: mapa nacional interativo com agrupamento por zoom, busca por raio e exportação CSV, páginas regionais para Barcarena/Pará e Potiguar/Açu, e nove áreas cobrindo poços da ANP (31.363), poços de água do SIAGAS (157.282), hidrogeoquímica histórica, modelagem 3D de aquífero, gradientes térmicos (1.858 BHT em 14 bacias) e gravimetria por satélite GRACE (-36 +/- 16 km3 no Urucuia em escala regional de ~300 km).

2. Explorar a Engenharia: nove estudos de caso de engenharia detalhando dados originais, desafios, arquitetura híbrida Mac + Azure (74.201 arquivos / 286,6 GB verificados por SHA-256 em São Paulo ZRS, zero portas abertas), benchmarks de OCR (Mac Vision + Azure Document Intelligence com 92,4% de recall combinado em 502 valores), guardas estequiométricas em meq/L e 121 suítes automatizadas de teste.

Cada estágio aparece com seu denominador real, sem misturar fases:
- 52.701 PDFs históricos da ANP inventariados (8.099 com dado estruturado extraído; 377 de 729 candidatos de revisão aceitos, sendo 360 provados por balanço em meq/L e 352 ainda na fila).
- 1.526 registros públicos ANP × SIAGAS liberados em 44 bacias e 26 estados (1.303 poços abandonados ou de injeção a até 1 km de água doce; ~830 sob filtro rígido). Proximidade é triagem, nunca prova de contaminação.
- 451 poços no modelo 3D do Açu em validação cruzada espacial (24 m de erro mediano até 10 km, 55-70 m entre 15 e 30 km e ~180 m além de 30 km; intervalos de 90% cobrindo 88,5%).
- No Pará (3.313 poços do SIAGAS em 131 municípios), 51% dos 76 poços públicos de Barcarena não informam o aquífero no cadastro nacional, e a estação federal RIMAS prevista para Paragominas em 2012 nunca foi instalada.

O motor interno (Orquestra), protótipos sem depósito e materiais comerciais continuam estritamente privados. O que vem de dado público sai sob AGPL-3.0 (código) e CC BY-SA 4.0 (dados e estudos), com scripts de reprodução e auditoria que qualquer pessoa pode rodar.

Feliz Natal para quem passa o ano transformando dado difícil em engenharia e ciência verificável.

Links do Atlas interativo, Casos de Engenharia, Portfólio e GitHub no primeiro comentário.

### Primeiro Comentário (Português)
Explorar a Ciência (Atlas & Mapa Interativo): https://prinny2.github.io/agua-brasil-aberto/
Explorar a Engenharia (Arquitetura & 9 Casos de Estudo): https://prinny2.github.io/agua-brasil-aberto/docs/engineering.html
Para Recrutadores & CTOs (Índice de Capacidades 90s): https://prinny2.github.io/agua-brasil-aberto/docs/recruiters.html
Página Regional Barcarena & Pará: https://prinny2.github.io/agua-brasil-aberto/docs/barcarena.html
Página Regional Potiguar & Açu: https://prinny2.github.io/agua-brasil-aberto/docs/potiguar.html
Repositório GitHub (AGPL-3.0 / CC BY-SA 4.0): https://github.com/prinny2/agua-brasil-aberto
Portfólio: https://prinny2.github.io/
