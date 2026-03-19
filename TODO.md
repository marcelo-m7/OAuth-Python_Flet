# TODO

## Estado atual
- A aplicação foi refatorada para uma arquitetura em camadas com `config`, `repositories`, `services`, `models` e `ui`.
- O fluxo principal agora usa autenticação local com password hash via `bcrypt` e persistência em banco via repositório configurável (`sqlite` por padrão e `mysql` preparado para produção).
- O branding visual foi atualizado para Monynha Softwares, com identidade mais consistente e mensagens de UX mais claras.

## O que foi concluído
- Remoção do padrão inseguro de armazenamento de passwords em texto plano no código novo.
- Introdução de suporte centralizado a `.env` com `.env.example`.
- Criação de `Database`, `UserRepository`, `TaskRepository`, `AuthService` e `TaskService`.
- Validações mínimas de formulário para nome, e-mail, password e título de tarefa.
- Base inicial de testes com `pytest` para hashing, autenticação e CRUD de tarefas.
- Ajustes de Docker e adição de `docker-compose.yml` como base para execução com MySQL.

## Pendências críticas
- Validar o fluxo completo com MySQL real em ambiente de integração; nesta iteração os testes cobrem `sqlite`.
- Criar migração formal para bases legadas caso exista tabela antiga com passwords em texto plano.
- Implementar gestão de sessão persistente segura; no momento a sessão é mantida apenas em memória da UI.

## Pendências importantes
- Adicionar logs estruturados e observabilidade básica.
- Introduzir migrations versionadas (ex.: Alembic ou scripts SQL versionados).
- Separar componentes visuais Flet em módulos menores dentro de `src/ui/`.
- Adicionar testes de integração para repositórios MySQL e testes de UI smoke.

## Melhorias incrementais
- Adicionar confirmação antes de exclusão de tarefa.
- Implementar estados de loading e skeletons na UI.
- Evoluir para suporte a labels, prioridades e datas.
- Preparar provider OAuth como opção complementar, sem conflitar com auth local.

## Bugs e limitações conhecidas
- O fallback de migração de password legado cobre apenas hash ausente/texto plano no momento do login; não faz migração em lote.
- `docker-compose.yml` sobe MySQL por padrão, mas o app continua configurável para `sqlite` via `.env`.
- Ainda não há recuperação de password, confirmação de e-mail ou rate limiting.

## Próximos passos recomendados
1. Criar pipeline CI com `pytest` e lint.
2. Executar teste de fumaça contra MySQL em container.
3. Implementar camada de sessão/token para persistência segura entre reinícios.
4. Modularizar mais a UI e preparar internacionalização.

## Observações para o próximo agente
- Preserve a separação entre UI, serviços e acesso a dados.
- Ao mexer em autenticação, nunca reintroduza passwords em texto plano e atualize os testes.
- Documente qualquer nova pendência ou risco aqui antes de encerrar a próxima iteração.
- Se for ativar MySQL em produção, preencha `.env` e valide criação de tabelas antes do deploy.
