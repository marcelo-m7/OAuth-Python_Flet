# AGENTS.md

## Objetivo
Manter e evoluir o projeto **Monynha TODO App** com foco em segurança, arquitetura sustentável, UX consistente e compatibilidade com deploy em Docker.

## Stack
- Python 3.11
- Flet para UI/web app
- Repositórios e serviços em Python
- Banco configurável: `sqlite` para dev/testes e `mysql` para produção
- `bcrypt` para hashing de passwords
- `pytest` para testes
- Docker / Docker Compose para execução containerizada

## Setup
1. Crie e ative um ambiente virtual.
2. Instale dependências com `pip install -e .[dev]` ou equivalente.
3. Copie `.env.example` para `.env` e ajuste as variáveis.
4. Rode `python src/main.py`.
5. Para stack containerizada, use `docker compose up --build`.

## Variáveis de ambiente
- `APP_NAME`, `APP_ENV`, `APP_HOST`, `APP_PORT`
- `DB_BACKEND` (`sqlite` ou `mysql`)
- `SQLITE_PATH`
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- `PASSWORD_MIN_LENGTH`
- `BRAND_NAME`, `BRAND_SIGNATURE`

## Estrutura relevante
- `src/main.py`: bootstrap da aplicação
- `src/config.py`: leitura e validação centralizada de configuração
- `src/models.py`: modelos de domínio
- `src/repositories.py`: acesso a dados e inicialização de schema
- `src/services.py`: regras de negócio e autenticação
- `src/ui.py`: interface Flet e branding Monynha
- `tests/test_services.py`: testes de unidade da lógica principal
- `TODO.md`: handoff técnico e pendências priorizadas

## Convenções de arquitetura
- Não misturar UI com queries SQL.
- Toda regra de negócio deve ficar em `services.py` ou módulos equivalentes.
- Toda operação de persistência deve passar por repositórios.
- Configuração deve ser lida apenas via `config.py`.
- Prefira refatorações incrementais e seguras; preserve compatibilidade com Docker.

## Segurança
- Nunca armazenar passwords em texto plano.
- Nunca hardcodar credenciais, secrets ou chaves.
- Toda password nova deve ser hash com `bcrypt` ou equivalente seguro.
- Validar inputs de autenticação e formulários antes de persistir.
- Se tocar em autenticação, atualizar testes obrigatoriamente.

## Branding e UX
- Respeitar identidade Monynha: visual limpo, profissional e consistente.
- Usar linguagem clara em PT para mensagens ao utilizador.
- Quando fizer sentido institucionalmente, manter assinatura `Marcelo Santos / Monynha Softwares`.
- Evitar aparência genérica de template de demonstração.

## Regras de qualidade
- Adicionar ou atualizar testes para lógica crítica.
- Documentar pendências, riscos e débito técnico no `TODO.md`.
- Manter mensagens de erro acionáveis e específicas.
- Evitar dependências desnecessárias e acoplamento forte a um backend específico.

## O que não deve ser feito
- Não reintroduzir autenticação insegura.
- Não espalhar acesso a banco diretamente em widgets Flet.
- Não deixar `.env` com valores sensíveis commitados.
- Não quebrar a execução por Docker sem documentar claramente.
- Não concluir alterações sem revisar impacto em segurança, testes e TODO.

## Checklist final para qualquer agente
- [ ] Configurações novas documentadas em `.env.example`.
- [ ] Segurança revisada: sem passwords em texto plano e sem credenciais hardcoded.
- [ ] Testes relevantes executados.
- [ ] `TODO.md` atualizado com estado atual e pendências.
- [ ] Compatibilidade com Docker revisada.
- [ ] Arquitetura preservada entre UI, serviços e repositórios.
