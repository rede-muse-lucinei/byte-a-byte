# Piloto v2 — frames Zach/DEBXP (2026-12-29)

Scripts usados atualmente no piloto aprovado, versionados por ordem de Lucinei em 2026-12-30.

| Arquivo | Uso |
|---|---|
| `frames-v2.py` | Gera os 6 frames 1920x1080 via Pillow (zonas DADO/PERGUNTA/CAMINHOS) |
| `piloto_v2.py` | Áudio novo por cena (TTS pt_BR), sincronia ffprobe, concat, loudnorm -14 |
| `manifesto.json` | Hashes, durações, comandos e exit codes (caminhos sanitizados) |

Lacunas: frames PNG via Pillow, não SVG; terminal estático, sem cast novo; sincronia por cena, sem alinhamento forçado. Sem MP4/áudio no repo.
