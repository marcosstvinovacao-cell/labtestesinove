# labtestesinove

Bot de perguntas e respostas para **Google Sheets**, limitado às planilhas autorizadas da sua conta/ambiente.

## O que este projeto faz

- Lê apenas as planilhas cujos IDs você definir em `ALLOWED_SPREADSHEET_IDS`.
- Usa uma service account do Google com permissão **somente leitura**.
- Responde perguntas em linguagem natural com IA, com instrução para **não inventar dados**.
- Se algo não estiver nas planilhas permitidas, responde que não encontrou.

## Configuração

### 1) Instale dependências

```bash
pip install -r requirements.txt
```

### 2) Configure variáveis de ambiente

Copie `.env.example` e ajuste para seu ambiente:

- `GOOGLE_SERVICE_ACCOUNT_FILE`: caminho do JSON da service account.
- `ALLOWED_SPREADSHEET_IDS`: IDs das planilhas permitidas (separados por vírgula).
- `OPENAI_API_KEY`: chave da API para responder com IA.
- `OPENAI_MODEL` (opcional): padrão `gpt-4.1-mini`.

> Importante: compartilhe as planilhas com o e-mail da service account para permitir leitura.

### 3) Rode o bot

```bash
python sheets_guardian_bot.py
```

Depois, faça perguntas como:

- "Quantos formulários recebemos por dia na aba Respostas?"
- "Qual cliente mais aparece no mês de janeiro?"
- "Me traga os 5 maiores valores registrados."

Digite `sair` para encerrar.

## Segurança / Escopo

O bot foi projetado para responder apenas com base nos dados carregados das planilhas autorizadas. Ele recebe no contexto só as abas dessas planilhas.

Se quiser, no próximo passo posso transformar isso em:

- API REST (para integrar com WhatsApp, Telegram ou painel interno);
- bot no Slack/Discord;
- dashboard com autenticação e histórico de perguntas.
