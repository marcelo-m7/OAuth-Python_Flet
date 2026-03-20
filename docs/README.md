# ToDo List App

Aplicação web em Flet com login via GitHub OAuth e armazenamento criptografado de tarefas por usuário autenticado.

## Requisitos

1. **Python**: utilize Python 3.9 ou superior.
2. **Dependências**: instale as dependências do projeto.
3. **GitHub OAuth App**: crie um OAuth App no GitHub com o callback apontando para `GITHUB_REDIRECT_URI`.

## Instalação

```sh
pip install -e .
```

## Configuração

### 1. Criar o arquivo `.env`

Crie um arquivo `.env` na raiz do repositório com base no arquivo `.env.example`:

```plaintext
GITHUB_CLIENT_ID="seu_client_id"
GITHUB_CLIENT_SECRET="seu_client_secret"
GITHUB_REDIRECT_URI="http://localhost:8080/oauth_callback"
APP_BASE_URL="http://localhost:8080"
HOST="localhost"
PORT="8080"
BIND_HOST="0.0.0.0"
FERNET_KEY=""
```

> Nunca versione segredos reais no repositório.

### 2. Configurar o OAuth App no GitHub

No painel do GitHub OAuth App configure:

- **Homepage URL**: a URL pública da aplicação, por exemplo `http://localhost:8080` ou `https://todo.exemplo.com`
- **Authorization callback URL**: o valor exato de `GITHUB_REDIRECT_URI`

A aplicação usa o fluxo OAuth do Flet com validação de `state`, troca segura do `code` por token no servidor e leitura do perfil GitHub apenas no retorno do callback.

## Como o login funciona agora

1. O usuário clica em **Continue with GitHub**.
2. O app redireciona para o GitHub usando o provider OAuth configurado com variáveis de ambiente.
3. O GitHub retorna para `GITHUB_REDIRECT_URI` com o callback.
4. O Flet conclui a troca de `code` por access token no backend e busca os dados mínimos do usuário (`id`, `login`, `name`, `email`, `avatar_url`).
5. O app cria ou atualiza o usuário localmente e abre as tarefas daquele usuário.
6. Nenhum access token é persistido no armazenamento do app.

## Executando a aplicação

```sh
python src/main.py
```

## Testes

```sh
python -m unittest discover -s tests
```

## Limitações atuais

- O fluxo end-to-end com GitHub real depende de credenciais válidas e de um callback URL acessível no navegador.
- Os testes automatizados atuais usam mocks para validar a lógica de configuração, tratamento de erro e criação de sessão do usuário.
