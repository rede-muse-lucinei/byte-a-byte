# Protótipo layouts — Mira/glass/A/B/C (2026-12-30)

Método Mira adaptado, sem código/templates do Mira (licença em conflito PolyForm Noncommercial x MIT).

| Arquivo | Uso |
|---|---|
| `index.html` / `render.py` | Cena HTML animada inicial + render frame a frame |
| `index-glass.html` / `render_glass.py` | Template escuro glassmorphism aprovado |
| `layout-a-zonas.html` | A: zonas quadro inteiro estilo Zach |
| `layout-b-catraca.html` | B: metáfora da catraca |
| `layout-c-codigo-terminal.html` | C: split código+terminal |
| `render_layouts.py` | Render determinístico dos 3 layouts |
| `manifesto-*.json`, `comparacao.md` | Evidência, hashes, comparação |

Lacunas: Chrome headless bloqueado na VM — MP4s via Pillow espelhando o HTML (simulação de layout, não render HTML provado); terminal do C desenhado, não cast real; `folha-layouts.png` e MP4/áudio fora do repo (binário/mídia).
