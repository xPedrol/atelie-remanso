# Remanso: roteiro

**Conceito em uma frase:** no alto do monte tudo é branco e quieto, até alguém pintar.

**Objetivo e CTA:** reservar uma aula experimental ("Reservar aula"). Ateliê fictício, nada é enviado.

**O mundo do tema:** Monte Olimpo, nuvem, mármore, oliveira, glicínia, riacho, linho. O branco é o lugar; a tinta é o que acontece nele.

**Fio condutor:** a tinta caindo no branco. Mancha de aquarela, gota, cor que inunda o desenho, pincelada, mistura. No fim uma trincha passa uma demão de branco, como o gesso que prepara a tela de novo, e a página recomeça.

## Identidade

| Nome | Hex | Papel |
|---|---|---|
| Branco | `#FFFFFF` | o lugar: fundo de quase tudo |
| Mármore | `#EEF1F6` | sombra clara, planos de apoio |
| Traço | `#28324E` | texto e linha do desenho |
| Riacho | `#3F6FC6` | cor principal da tinta e dos botões |
| Oliveira | `#8FAE86` | folhas |
| Glicínia | `#A99BDD` | flores |
| Alvorada | `#F0A58F` | calor |
| Sol | `#F0C95C` | ponto de luz |

- **Tipo:** Marcellus nos títulos (letra de inscrição romana, sóbria), Hanken Grotesk no texto.
- **Desenho 3D:** low poly de cartum. Cor chapada, sombra em dois tons com borda dura, linha de nanquim que treme de leve, hachura na sombra. Nada de textura realista.
- **Voz:** calma, frase curta, concreta.
- **Trocado a pedido:** saíram a parede malva, a fonte larga, os cartões sobre o quintal e os três quadros iguais na parede.
- **Trocado na revisão contra o genérico:** "grego" costuma virar Cinzel, dourado e friso de meandro. Aqui o Olimpo é altitude, nuvem e silêncio.

## Linguagem de movimento
Ritmo de nuvem e de água. `cubic-bezier(.22,.7,.12,1)`, 1,2 a 1,8 s.
1. Aquarela que se espalha no papel (abertura).
2. Gota que cai e vira borrão (apresentação).
3. Cor que inunda um desenho branco (pátio, mestres).
4. Pintura que se faz pincelada por pincelada (técnicas).
5. Tinta que escorre (final).
Nunca se movem: textos de leitura e botões.

**Tecnologia:** modelos low poly por código no Blender (`3d/`), traço e luz de desenho em tempo real no three.js, tinta em shader. Nenhum modelo de terceiros.
**Momentos-assinatura:** o pátio branco que ganha cor; a tela no tripé em que a pessoa pinta.
**Som:** nenhum.

## Seções
1. **Abertura.** O monte entre nuvens aparece em aquarela pálida. O mouse deixa manchas; clicar respinga. Título grande, frase, botão. A base da pintura se dissolve num desfoque branco, sem mostrar o limite da seção.
   ```
   +------------------------------+
   |        /\     nuvem          |
   |   Remanso                    |
   |   ~~~ monte ~~~              |
   |   frase              dica    |
   +------------------------------+
   ```
2. **Gota (apresentação).** Uma gota azul cai com a rolagem, bate e abre um borrão com respingos. O texto de apresentação está dentro dele, em branco. Atrás, só algumas colunas.
3. **Pátio.** Só o bloco 3D no branco, sobre nuvens. Começa como desenho sem cor; rolando, a cor sai do cavalete e inunda tudo. Arrastar gira, clicar joga tinta, passar o mouse faz os vasos pularem, as folhas abrirem e a pintora olhar. Atrás, vento em linhas que se enrolam e poucas pombas viajando da esquerda para a direita, que desviam do mouse. Um título, nenhuma caixa.
4. **Técnicas.** Três estudos sem moldura, pintados direto na página: óleo, aquarela, guache. Alternados à direita e à esquerda, pintam-se com a rolagem. O mouse arrasta o óleo, molha a aquarela e cobre o guache; depois a pintura se refaz. Ruínas pequenas ao lado dos textos.
5. **Sua vez.** Tela branca num tripé à direita, em diagonal. À esquerda: técnica, cor, tamanho, desfazer, tela nova, baixar.
   ```
   +------------------------------+
   | Sua vez            ______    |
   | o o o técnica     /     /|   |
   | o o o o o cor    /_____/     |
   | ---o--- tamanho   /| \       |
   +------------------------------+
   ```
6. **Mistura.** Cinco poças de cor com nome da natureza. Arrastar uma para dentro da outra mistura o pigmento de verdade. Casinhas e templo redondo na névoa.
7. **Bancada.** O que está incluído, em objetos gigantes de estúdio que passam na horizontal: tubo, pincéis, paleta, balde, café. Estão numa mesa de mármore com frascos, caderno, limões, ânfora e uma cabeça de estátua; um fio de tinta sai do tubo e corre pela mesa com a rolagem, mudando de cor. Colunas e templos ao fundo.
8. **Mestres.** Três bustos de mármore em colunas. A cor escorre da cabeça para baixo e eles viram gente.
9. **Semana.** Cinco turmas, cada uma uma pincelada larga.
10. **Tela em branco.** Linho com marcas de uso e um pincel largado, convite e botão. Ao rolar, o pincel é recolhido e uma trincha cobre tudo de branco; nesse branco o monte volta a ser pintado.

## Interface fixa
Nome à esquerda, "Reservar aula" à direita. Mais nada.

## Restrições
Marca e professores fictícios, avisado no fim. Tudo é gerado por código.
