# Agenda Médica

Aplicação web para consulta de agendamentos médicos, desenvolvida como desafio
técnico do processo seletivo da TimeSaver.

## Descrição da solução

A aplicação possui duas partes:

1. **Web app (Flask)** — tela de login (autenticação contra um banco SQLite) e
   tela principal com a agenda de consultas, exibida em uma tabela
   [Tabulator](https://tabulator.info/), com busca por paciente, CPF ou médico.
2. **API mockada (Flask, serviço separado)** — simula a API externa de uma
   clínica, retornando os dados de agendamentos em JSON. O backend da web app
   faz uma requisição HTTP para esse serviço após o login.

Os dois serviços rodam em containers Docker separados, orquestrados por um
único `docker-compose.yml`.

## Tecnologias utilizadas

- Python 3.12 / Flask
- SQLite (autenticação de usuários)
- Requests (chamada HTTP à API de agendamentos)
- Tabulator.js (tabela interativa no front-end)
- Docker / Docker Compose
- Pytest (testes automatizados)

## Como executar com Docker

```bash
docker compose up --build
```

Isso vai:
- construir e subir o serviço `mock_api` na porta `5001`;
- construir e subir o serviço `web` na porta `5000`, que já roda o
  seed do banco (cria o usuário de teste) automaticamente ao iniciar.

Acesse: http://localhost:5000

## Credenciais do usuário de teste

- **Usuário:** `admin`
- **E-mail:** `admin@timesaver.com`
- **Senha:** `admin123`

## Como executar sem Docker (opcional)

Em dois terminais separados:

```bash
# Terminal 1 - API mockada
cd mock_api
pip install -r requirements.txt
python app.py

# Terminal 2 - Web app
pip install -r requirements.txt
python seed.py
python run.py
```

Configure `MOCK_API_URL=http://localhost:5001/agendamentos` (já é o padrão)
via variável de ambiente ou arquivo `.env` (veja `.env.example`).

## Exemplos de uso

- Acesse `http://localhost:5000`, faça login com as credenciais acima.
- Na tela de agenda, a tabela carrega automaticamente os agendamentos.
- Digite um nome, CPF ou nome de médico no campo de busca para filtrar.
- Para testar os cenários de falha da API, é possível chamar diretamente:
  - `GET /api/agendamentos?simular=vazio` — nenhum agendamento
  - `GET /api/agendamentos?simular=indisponivel` — API fora do ar
  - `GET /api/agendamentos?simular=invalido` — resposta em formato inesperado
  - `GET /api/agendamentos?simular=campos_faltando` — registros incompletos

## Rodando os testes automatizados

```bash
pip install -r requirements.txt
pytest -v
```

Os testes cobrem: login válido, login inválido, acesso sem autenticação,
retorno normal da API, retorno vazio e falha da API externa.

## Decisões técnicas e limitações conhecidas

- A "API de agendamentos" foi implementada como um segundo serviço Flask
  simples (mockado), rodando em container próprio, conforme permitido pelo
  enunciado.
- A busca/filtro na tela principal é feita no lado do cliente (Tabulator),
  já que o volume de dados é pequeno; em um cenário real com grande volume,
  o ideal seria filtrar no backend/banco de dados.
- Erros de rede, respostas inválidas, campos ausentes e indisponibilidade da
  API são tratados no backend (`/api/agendamentos`), sempre retornando uma
  mensagem amigável ao usuário e nunca expondo stack traces.
- Por simplicidade, a sessão do usuário é mantida via cookie de sessão padrão
  do Flask (não há refresh token/JWT), o que é suficiente para o escopo do
  desafio.
- Não foram implementados cadastro de novos usuários nem recuperação de senha,
  por estarem fora do escopo descrito.
