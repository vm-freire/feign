# Vila dos Disfarces

Jogo de dedução social para sala de aula, inspirado no Feign (Steam), com arte e nome originais.
Feito para uma turma de cerca de 34 alunos do 3º ano, num projeto de estudos de programação.
Tudo fica num arquivo só: `index.html` (HTML, CSS e JS, sem build).

## Como funciona
- O computador do professor, ligado no projetor, abre o jogo e toca em "Criar sala no telão". Ele vira o anfitrião (host) e guarda todo o estado do jogo.
- Os alunos abrem o mesmo link no celular, digitam primeiro o código de 4 letras e depois o nome, e montam o personagem (cor e chapéu). Não tem login.
- A conexão é feita com PeerJS (WebRTC) pelo servidor público gratuito 0.peerjs.com. O ID do host é `viladisfarces26-` + código.
- A hospedagem é estática: GitHub, depois Vercel.

## Pedidos do professor (manter)
- Visual no estilo do Feign: vila vista de cima, casas em volta de uma praça, personagens gomosos com chapéus, noite escura com janelas acesas, animações e efeitos sonoros.
- Nada com "cara de IA": sem emoji, sem gradientes roxos genéricos. O traço é desenhado à mão, com contorno marrom escuro (#2d2118).
- Sem chat: a turma conversa pessoalmente.
- Aba de Instruções detalhada (o jogo e cada função). Dentro do jogo, a carta mostra só um resumo curto da função.
- Cada celular mostra a animação da sua própria ação à noite: o personagem anda até a casa escolhida, aparece um aviso ("Atacou!", "Prendeu"...), visitantes chegam como sombras e o ataque aparece se a pessoa for alvo.
- O telão mostra o ataque na casa da vítima (sombra de olhos vermelhos e "BU!") e quem é votado sai voando de balão.
- Tem que aguentar queda de internet sem perder o progresso (veja abaixo).

## Funções (times por cor)
- **Inocentes (verdes):** Médico, Louco (recebe uma função falsa e nada funciona), Policial, Vigia, Investigador, Armadilheiro, Rastreador, X9 (revela uma função de dia, 1 vez), Provocador (+2 votos, 1 vez). Aldeão entra como recheio quando faltam funções.
- **Impostores (vermelhos):** Impostor (quem elimina), Faxineiro, Acusador.
- **Neutros (azuis):** Sobrevivente, Assassino em Série, Homem-Bomba, Ladrão, Feiticeiro, Assombração.
- Ordem da noite em `resolveNight()`: Policial prende, armadilhas, ataques, Médico protege, informações.
- Decisões tomadas sem especificação (podem mudar):
  - O X9 revela durante a manhã ou a conversa.
  - Se o Impostor cair, o Faxineiro ou o Acusador vira Impostor.
  - O Ladrão assume o time da vítima.
  - Assombração votada conta como vencedora no fim, mas o jogo continua.
  - Vigia e Rastreador não contam como visita.

## Estrutura do código (dentro do `<script>`)
- `blob()`, `hat()`, `face()`, `avatar()`: personagens em SVG. O avatar é `{s: chapéu, c: cor, f: rosto}` (15 chapéus, 16 cores, 7 rostos).
- `mapStatic()`, `houseSVG()`, `mapSync()`, `go()`: mapa e movimento (transições CSS em `<g>` SVG). O personagem vira para o lado em que anda (`.dir`/`.left`), inclina, levanta poeira (`fxDust`) e a porta da casa abre (`doorOpen`).
- `syncGraves()`: túmulo na frente da casa de quem morreu. `houseDark()`: apaga as luzes de uma casa.
- Efeitos: `fxAttack` (sombra com faca se esgueira, bate na porta, luzes apagam, garras + BU, fantasma sobe; com `saved` aparece o escudo e a sombra é jogada longe), `fxGhostRise`, `fxBoomHouse`, `fxSpellDeath`, `fxReveal` (holofote + carta virando do X9), `fxBalloon`, `fxKnock`, `fxSlash`, `boomPop`, `jailBars`, `trapSnap`, `footsteps`.
- `propSVG()`/`propFx()`: objeto animado de cada função em cima da casa visitada (lupa, cruz, grades, binóculo, armadilha, pegadas, vassoura, carimbo SUSPEITO, bomba, estrelas, vela, megafone, saco, faca).
- `visitAnim()`: o personagem sai de casa, bate na porta do alvo, usa o poder e volta. Usado por `playReplay()` (celular) e pela vitrine.
- Velocidade: `AN` (1 normal, 1.5 lentas, 2 bem lentas; padrão 1.5) é escolhida no telão (`S.set.an`, campo "Animações") e vai para os celulares em `v.an`. Os temporizadores das animações usam `later()` (= `setTimeout` vezes `AN`) e as animações CSS do mapa ficam mais lentas por `playbackRate` (`anScan()`/`anWatch()`). Animação nova deve usar `later()`, não `setTimeout`.
- Celular sem piscar: `renderPlayer()` só recria o painel quando a fase muda; dentro da fase troca apenas o cabeçalho (`.ppH`) ou o corpo (`.ppB`) se o HTML mudou. Nada aleatório dentro do HTML (o piscar dos olhos usa atraso fixo por avatar).
- Tablet ou celular deitado (largura ≥ 700 e tela mais larga que 5:4): mapa à esquerda, painel à direita. No celular o mapa usa `meet` e `cam()` nunca corta a área pedida.
- Tela cheia: `toggleFS()`, botões com a classe `.bFs` (telão, vitrine, tela inicial e sala de espera do celular) e a tecla F fora do celular.
- `showShowcase()`: vitrine com todas as animações em sequência, aberta com `?vitrine` (link "Ver todas as animações" na tela inicial).
- As mortes da noite levam `how` (`attack`, `bomb`, `spell`) para o telão escolher a animação.
- `ROLES`, `RHELP`, `openHelp()`, `openRoles()`: funções e instruções.
- Host: `startHost()`, `openHostPeer()`, `hostMsg()`, `hostAct()`, `assignRoles()`, `resolveNight()`, `resolveVote()`, `checkWin()`, `viewFor()` (o que cada jogador pode ver), `buildHud()`.
- Celular: `connectRoom()`, `ensurePeer()`, `connectHost()`, `retryLater()`, `playerMsg()`, `renderPlayer()`.
- Mensagens: o cliente manda `hello`, `join`, `ok`, `act {target, x}`, `vote`, `x9` e `ping`. O host manda `room`, `state {v}`, `err`, `kick` e `ping`.

## Resistência a quedas
- O host salva o estado em `localStorage` (`vdd_host`) a cada mudança. Depois de uma queda, o botão "Continuar a sala" reabre a mesma sala com o mesmo ID; se o servidor ainda segurar o ID, ele tenta de novo a cada 3 segundos.
- O relógio pausa enquanto o host está offline.
- Conexão: `PEER_OPT` tem vários STUN e os TURN públicos do PeerJS (para redes que bloqueiam conexão direta). O celular fecha e refaz uma conexão presa por mais de 9 segundos, e só diz "Sala não encontrada" depois de 5 respostas seguidas de sala inexistente e 20 segundos tentando. O host confere o próprio peer a cada batida e reconecta se cair.
- Heartbeat a cada 3 ou 4 segundos nos dois lados: o host marca um aluno como offline depois de 13 segundos sem sinal, e o celular reconecta depois de 11 segundos sem sinal.
- O celular guarda `vdd_active` e o seu `pid` em `localStorage`, então volta sozinho para a sala ao reabrir a página.
- Quem trocou de aparelho pode reentrar com o mesmo nome: o jogo reaproveita o lugar de um jogador que está offline.

## Testes
A pasta `teste/` tem um PeerJS falso, feito com BroadcastChannel (`mock.js`), uma página de bots (`bots.html`) e um script Playwright (`prints.py`) que joga uma partida com 12 jogadores e tira prints.
- Rode `python3 -m http.server` com o `index.html` e esses arquivos na mesma pasta.
- O script redireciona as requisições do peerjs para `mock.js`.
- Ajuste os caminhos `SRV` e `OUT`, e `executable_path` do Chrome, para a sua máquina.
- Use `bring_to_front()` antes de capturar: abas em segundo plano congelam as animações.

## Pendências e ideias
- Testar em celulares reais e na rede da escola. Algumas redes bloqueiam WebRTC; nesse caso, um servidor TURN ou uma troca para WebSocket próprio resolveria.
- O servidor público do PeerJS não tem garantia de funcionamento. Vale considerar hospedar o próprio PeerServer.
- O papel de cada jogador nunca vai para os outros celulares (`viewFor` filtra). Mesmo assim, o host guarda tudo, então não abra o DevTools no telão durante a partida.
