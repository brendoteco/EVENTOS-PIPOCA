<div align="center">

<img src="icone-192.png" width="96" alt="Ícone do Eventos Pipoca">

# 🍿 Eventos Pipoca

### Eventos de Brasília ⇄ Luziânia pra vender pipoca

**[▶️ Abrir o site](https://brendoteco.github.io/EVENTOS-PIPOCA/)** ·
[📱 QR Code](qr-eventos.png) ·
[🗓️ Lista viva de eventos](eventos.json)

<img src="qr-eventos.png" width="160" alt="QR Code do Eventos Pipoca">

_Aponte a câmera pro QR pra abrir no celular._

</div>

---

## O que ele faz

Acha os eventos do corredor **Brasília ⇄ Luziânia** (Valparaíso, Cidade
Ocidental, Novo Gama, Gama, Ceilândia, Taguatinga e entorno) pra vender
pipoca — com **dia exato, local, rota no mapa e contato do organizador**
pra pedir autorização antes de ir.

| Recurso | Como funciona |
|---|---|
| 🔎 **Pesquisar eventos agora** | Busca a lista atualizada na hora e avisa quantos eventos novos achou. Também pesquisa sozinho ao abrir (se a última busca tem +6h) e **todo dia às 8h** pelo GitHub Actions. |
| ✅ **Sem autorização** | Botão verde: só rua, feira e lugar público — vender no entorno, respeitando a regra do local e da prefeitura. |
| 🔒 **Só com autorização** | Botão vermelho: local fechado — pedir ao organizador antes de ir. Na dúvida, o evento nasce aqui (nunca promete que pode vender sem pedir). |
| 🗓️ **Mês inteiro** | Escolha o mês e veja **todos** os eventos dele, com dia exato e local, pra decidir qual ir. |
| 📅 **Dia exato** | Filtros Hoje / Amanhã / Próximos 7 dias / Fim de semana + calendário de um dia só. Selo 🔥 É hoje / ⏰ Amanhã / Em X dias em cada card. |
| 🗺️ **Mapa num toque** | **Rota no mapa** (Google Maps) e **Waze** direto pro endereço do evento. |
| 💬 **Contato do organizador** | Botão **WhatsApp** (já abre com o pedido de autorização escrito) e **Ligar** quando o número é público; senão, Instagram/Sympla/site. **Nenhum número inventado.** |
| 📋 **Pedido pronto** | Copia o texto de pedido de autorização do Pipoca Express pra colar em qualquer contato. |
| 📌 **Meu andamento** | Quero ir → Pedi autorização → ✅ Autorizado / Negado, sincronizado entre os celulares (Firebase). |
| 📊 **Painel** | Eventos futuros, acontecendo hoje, sem autorização e já autorizados — toque num número pra filtrar. |
| 📅📤 **Agenda e compartilhar** | Baixa o evento pra agenda do celular (.ics), compartilha o evento/site e copia a lista filtrada pra colar no WhatsApp. |
| ➕ **Adicionar evento** | Achou um evento que não está na lista? Cadastra na hora, com telefone e tipo de autorização. |
| 📱 **App no celular** | Ícone próprio, tela cheia e funciona sem internet com a última lista salva (PWA). |

## Como usar no celular

1. Abra **https://brendoteco.github.io/EVENTOS-PIPOCA/** (ou leia o QR acima).
2. Toque em **🔎 PESQUISAR EVENTOS AGORA**.
3. Escolha **✅ SEM AUTORIZAÇÃO** ou **🔒 SÓ COM AUTORIZAÇÃO** e o mês.
4. No evento que interessar: **🗺️ Rota** pra ir, **💬 WhatsApp** pra pedir autorização.
5. Marque o andamento em **📌 Meu andamento**.
6. Pra virar atalho: **⋮ do Chrome → Adicionar à tela inicial**.

## Como funciona por dentro

```
index.html                  o site inteiro (celular primeiro, sem biblioteca)
eventos.json                lista viva — atualizada pela busca automática
manifest.webmanifest        nome/ícone do atalho (PWA)
sw.js                       offline sem travar versão velha (rede primeiro)
icone-192.png / icone-512.png
qr-eventos.png / .svg       QR do site
scripts/atualizar_eventos.py  busca diária no Sympla (corredor + 75 dias)
.github/workflows/          roda a busca todo dia 08h de Brasília
tests/teste.js              teste da página (node tests/teste.js, com jsdom)
```

- **Busca automática:** todo dia às 8h o GitHub Actions procura eventos
  futuros no Sympla (Brasília, Luziânia, Valparaíso e entorno), sem
  curso/palestra, classifica sem/com autorização, tenta achar o
  WhatsApp/telefone **publicado** na descrição e commita `eventos.json`
  se mudou. Se a busca falhar, a lista atual fica intacta.
- **Contato honesto:** só entra contato que o organizador publicou
  (WhatsApp/ligação, Instagram, e-mail oficial ou "Falar com o
  organizador" no Sympla). Nada é inventado.
- **Sincronização:** andamento e eventos adicionados à mão ficam no
  Firebase (`eventosPipoca/estado`, nó isolado) e aparecem nos outros
  celulares. A lista de eventos vem do `eventos.json` do repositório.
- **Sem servidor:** GitHub Pages (branch `main`, pasta raiz).

## Publicar uma atualização

Subir na raiz do repositório: `index.html`, `eventos.json`,
`manifest.webmanifest`, `sw.js`, `icone-192.png`, `icone-512.png`,
`qr-eventos.png`, `qr-eventos.svg`, `README.md` — e nas pastas:
`scripts/atualizar_eventos.py`,
`.github/workflows/atualizar-eventos.yml`, `tests/teste.js`.
Depois conferir em https://brendoteco.github.io/EVENTOS-PIPOCA/
(fechar e abrir de novo pra pegar a versão nova).

## Regras da casa

- Evento novo da busca automática já nasce classificado; **na dúvida,
  só com autorização**.
- Telefone/WhatsApp já cadastrado **nunca é apagado** pela busca.
- Antes de ir vender, **confirmar a autorização** — o selo do card é
  uma orientação, não uma permissão.

---

<div align="center">

🍿 **Pipoca Express** · Brasília ⇄ Luziânia

</div>
