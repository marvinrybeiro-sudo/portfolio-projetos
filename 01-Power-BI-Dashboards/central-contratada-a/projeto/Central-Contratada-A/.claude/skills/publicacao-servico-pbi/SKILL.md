---
name: publicacao-servico-pbi
description: Publicar e governar no Power BI Service — workspace, App e público, licenças (Pro, PPU, Premium/Fabric), política de visuais do AppSource (Deneb) no tenant, credenciais de fonte por site, atualização agendada e fuso UTC, RLS, gateway, endosso e roteiro de primeira publicação. Usar ao preparar, publicar, compartilhar ou administrar o relatório.
---

# Publicação no Power BI Service

## 1. Antes de publicar (gate)
- [ ] QA de números fechado (skill `validacao-numeros`) e checklist de QA assinado.
- [ ] Nenhuma alteração pendente no Power Query; fontes **estáticas** (skill `power-query-sharepoint`).
- [ ] Visuais personalizados permitidos no tenant (Deneb é do AppSource, gratuito/MIT, certificado — a dúvida é **política** do admin: Inserir › Mais visuais › AppSource; se bloqueado, pedir à TI a lista de visuais organizacionais).
- [ ] Página inicial salva como ativa, filtros/indicadores no estado inicial, sem seleções de teste salvas.

## 2. Licenças (resumo)
| Cenário | Precisa |
|---|---|
| Autor publica e usuários consomem em workspace compartilhado | Pro para autor **e** consumidores |
| Workspace em capacidade Premium/Fabric (F64+) | consumidores só precisam de licença gratuita |
| PPU | todos com PPU |
Confirmar com a TI; registrar no plano de publicação.

## 3. Workspace e App
- Workspace do projeto (não "Meu workspace"); funções: Admin (2), Membro (dono), Colaborador, Visualizador.
- Distribuir via **App** (público por grupo do AD), não compartilhando o relatório solto.
- Endosso "Promovido" depois do QA; descrição e contato no App.

## 4. Atualização
- Credenciais: Configurações do modelo semântico › Credenciais da fonte — **uma por site do SharePoint** (OAuth2, Conta organizacional); privacidade Organizacional.
- Agendamento em horário local, lembrando que `TODAY()`/`NOW()` no Serviço é **UTC** (EMPRESAX: UTC−3 → depois das 21h "hoje" já é amanhã). Use `[Data de Referência]` com ajuste se o relatório depende do dia.
- Arquivos na nuvem não precisam de gateway; fonte local sim.
- Alerta de falha por e-mail para o dono.

## 5. RLS
Funções definidas no modelo, testadas em "Exibir como" no Desktop e no Serviço; membros por grupo do AD.

## 6. Depois de publicar
Abrir como usuário de teste, conferir 3 números da referência, a navegação, o Deneb carregando, a atualização agendada rodando. Registrar data, versão e link no plano de publicação e no `CLAUDE.md`.
