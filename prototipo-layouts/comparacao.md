# Comparação — cena HTML animada estilo Mira × piloto v2 PNG

Cena prototipada: Ep.4 fronteira `idade >= 18`, fala de 6,28s, 1920×1080/30fps.
Método adaptado do Mira, sem código/templates deles (licença em conflito).

| Critério | Piloto v2 (PNG estático) | Protótipo Mira (HTML animado) |
|---|---|---|
| Movimento | Frame parado durante a fala inteira da cena | Elementos entram em coreografia (dado 0,10s → pergunta 1,20s → caminhos 2,60s → SIM acende 4,10s) e depois loop sutil (pulso/glow no caminho ativo, NÃO apagado) |
| Sincronia | Por cena/duração, delta máx. 0,013s; dentro da cena nada acompanha a fala | Por elemento, timeline declarada no manifesto; entrada de cada elemento casa com o trecho da fala por construção. Delta palavra a palavra não medido (sem alinhamento forçado) nos dois |
| Custo de produção | 1 PNG por cena, render instantâneo | HTML + timeline por cena; render 188 frames em ~28s nesta VM; cena nova reaproveita template/zonas |
| Determinismo | Total (imagem fixa) | Total por construção: estado é função pura de t, frame = t×30, sem relógio de parede no render. HTML jogável no navegador com a mesma timeline |
| Formatos derivados | Refazer frame para 9:16/1:1 | HTML reflui para 9:16/1:1 (Shorts) sem redesenhar — não prototipado aqui |
| Riscos | Visual morto, terminal nasce inteiro (lacuna cena 6) | Loop pode distrair em código/terminal (usar só em conceito); render HTML real depende de Chrome headless, bloqueado nesta VM — MP4 saiu de render Pillow espelhando a timeline, divergência HTML×MP4 possível em fonte/glassmorphism |

## Veredito técnico
Para cena de conceito, o HTML animado ganha: movimento acompanha a fala, loop mantém vivo sem distrair, e a timeline declarada satisfaz o gate de sincronia por elemento da Nagoya por construção. Para código/terminal, manter terminal real DEBXP e código numerado; animação só na entrada.
Pré-requisito para adotar no completo: renderizador HTML real (Chrome headless liberado ou puppeteer) para o MP4 sair do próprio HTML, eliminando o espelho Pillow.
