# earnings-calendar · Calendário de resultados da sua lista

**Faça fork, edite um único arquivo de lista e, toda semana, um calendário com as datas de resultados da sua lista para os próximos 30 dias é gerado automaticamente: uma tabela Markdown e um arquivo .ics importável. Sem chave de API, sem servidor.**

> ⚠️ **Não é recomendação de investimento / Not investment advice**
> Esta ferramenta apenas transforma datas de resultados anunciadas publicamente em um calendário: sem classificações, sem previsões, sem sugestões de compra ou venda. As datas são provisórias: as empresas as remarcam; confirme sempre na página de relações com investidores (RI) da empresa.
> Somente fatos.

[中文](README.md) · [English](README.en.md) · [Español](README.es.md)

## Como fica o calendário

O `calendar.md` é agrupado por semana. De uma execução real em 2026-11-27 (lista de verificação CRM / AVGO / NKE, datas retornadas ao vivo pela fonte de dados):

```markdown
## Week of 2026-11-30

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-02 | CRM | Salesforce, Inc. | After market close | Oct/2026 |

## Week of 2026-12-07

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-09 | AVGO | Broadcom Inc. | After market close | Oct/2026 |

## Week of 2026-12-14

| Date | Symbol | Company | Time (ET) | Fiscal quarter ending |
|---|---|---|---|---|
| 2026-12-17 | NKE | Nike, Inc. | After market close | Nov/2026 |
```

No `earnings.ics`, cada data de resultados é um evento de dia inteiro com um lembrete integrado 3 dias antes (VALARM): importe para o seu aplicativo de calendário e pronto.

Os símbolos sem data de resultados na janela são listados com transparência no fim do calendário («No earnings date found in this window»). A lista de exemplo incluída (AAPL / MSFT / SPY) divulga resultados no fim de janeiro de 2027, fora da janela de 30 dias, então o calendário gerado dela mostra atualmente esse estado vazio: coloque a sua própria lista e ele se preenche.

## Instalação (5 minutos)

1. **Faça fork deste repositório.**
2. **Edite `watchlist.txt`**: um código dos EUA por linha.
3. **Ative o fluxo de trabalho**: no seu fork, abra a aba **Actions** e habilite «Earnings calendar» (o GitHub desativa fluxos agendados em forks por padrão).
4. Pronto. Ele atualiza `calendar.md` e `earnings.ics` toda segunda-feira às 13:00 UTC e os envia de volta; você também pode executá-lo manualmente (workflow_dispatch).
5. **Assine**: adicione o link raw do `earnings.ics` do seu fork à opção «assinar calendário» do seu aplicativo, ou baixe e importe o arquivo.

Teste local:

```bash
python3 earnings.py   # Somente biblioteca padrão do Python, sem pip install
cat calendar.md
```

## Opcional: uma Issue quando faltarem 3 dias ou menos

Desativado por padrão. Para ativar, adicione a variável do repositório `CREATE_REMINDER_ISSUE` = `true` (Settings → Secrets and variables → Actions → Variables). O fluxo abrirá uma Issue sempre que uma empresa da sua lista divulgar resultados dentro de 3 dias.

## Definições e limites

- **Janela**: os 30 dias a partir de hoje (31 dias incluindo hoje), consultados dia por dia.
- **Time (ET)**: `Before market open` (antes da abertura), `After market close` (após o fechamento) ou `Time not announced` quando a fonte não informa o horário.
- **Não encontrado ≠ não divulga**: uma empresa pode ainda não ter anunciado a data ou divulgar fora da janela; ETFs (p. ex., SPY) não divulgam resultados. Um código inválido aparece na seção «não encontrado» e nunca interrompe a execução.
- **Falhas da fonte**: se a fonte de dados falhar em alguns dias, o calendário indica exatamente quais, e esses dias podem estar incompletos.
- **Datas provisórias**: as empresas remarcam ou confirmam em cima da hora; para o que importa, verifique a página de RI da empresa.

## Fonte de dados

O endpoint público do calendário de resultados da Nasdaq (`api.nasdaq.com/api/calendar/earnings`, não oficial, sem chave). A ferramenta consulta com ritmo prudente: 31 requisições por execução, com 0,35 s de intervalo. Se o endpoint deixar de existir, o calendário dirá quais dias falharam em vez de inventar datas.

Exemplo de conferência: a data da AVGO acima (2026-12-09, após o fechamento) coincide com a página de resultados da Broadcom no MarketBeat; ambas a marcam como estimada.

## Projetos irmãos

- [stock-review-lite](https://github.com/Ezra-Zhao/stock-review-lite): uma tabela diária de revisão factual da sua lista após cada fechamento.
- [watchlist-alerts](https://github.com/Ezra-Zhao/watchlist-alerts): abre uma Issue quando um símbolo da sua lista cruza os limites que você define.

## Licença

MIT © 2026 Guangyi Zhao
