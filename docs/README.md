# Monynha TODO App

Aplicação de gestão de tarefas construída com **Python + Flet**, com foco em segurança, organização arquitetural e evolução incremental.

## Destaques
- Autenticação local com hash seguro de password usando `bcrypt`.
- Arquitetura em camadas: configuração, repositórios, serviços e UI.
- Persistência configurável para `sqlite` (desenvolvimento) e `mysql` (produção).
- UI com branding Monynha Softwares.
- Dockerfile e `docker-compose.yml` para execução local e futura evolução de deploy.

## Setup rápido
```bash
cp .env.example .env
pip install -e .[dev]
python src/main.py
```

## Variáveis de ambiente
Veja `.env.example` para a lista completa. Os grupos principais são:
- App: `APP_NAME`, `APP_ENV`, `APP_HOST`, `APP_PORT`
- Branding: `BRAND_NAME`, `BRAND_SIGNATURE`
- Segurança: `PASSWORD_MIN_LENGTH`
- Banco: `DB_BACKEND`, `SQLITE_PATH`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

## Docker
```bash
docker build -t monynha-todo .
docker run --env-file .env -p 8080:8080 monynha-todo
```

## Docker Compose
```bash
docker compose up --build
```

> Para usar MySQL, defina `DB_BACKEND=mysql` no `.env` e preencha as credenciais correspondentes.
