# Estrutura

## Árvore de `.ia/`

```text
.ia/
  README.md
  adapters/
    claude/
      README.md
    codex/
      README.md
    cursor/
      README.md
  agents/
    back/
      dba.md
      frontend-integration.md
      implementer-back.md
      test-engineer-back.md
    front/
      accessibility-reviewer.md
      design-critic.md
      implementer-front.md
      ui-designer.md
    shared/
      benchmark.md
      code-reviewer.md
      memory-curator.md
      planner.md
  memory/
    INDEX.md
    README.md
    active/
      .gitkeep
    decisions/
      .gitkeep
    feedback/
      .gitkeep
    user/
      .gitkeep
  references/
    back/
      api-contract.md
      authorization-and-errors.md
      data-and-history.md
      e2e-testing.md
      history-timeline.md
      integrations.md
      layers.md
      state-flows.md
      testing.md
    front/
      accessibility.md
      components.md
      composition.md
      craft.md
      data-and-states.md
      design.md
      feature-structure.md
      forms-and-modals.md
      lists-and-drawers.md
      navigation.md
      state-management.md
      testing.md
      ux-laws.md
    shared/
      working-rules.md
      writing.md
  scripts/
    check-links.sh
  skills/
    back/
      database-review/
        SKILL.md
      e2e-tests/
        SKILL.md
      new-endpoint/
        SKILL.md
      new-integration/
        SKILL.md
      new-migration/
        SKILL.md
      review-architecture/
        SKILL.md
      sync-api-collection/
        SKILL.md
    front/
      debug-ui/
        SKILL.md
      design-plan/
        SKILL.md
      design-review/
        SKILL.md
      fix-errors/
        SKILL.md
      new-feature/
        SKILL.md
      write-tests/
        SKILL.md
    shared/
      discover-project/
        SKILL.md
      pr-description/
        SKILL.md
      write-doc/
        SKILL.md
      write-spec/
        SKILL.md
  stacks/
    java-spring.md
    pytest.md
    react-next.md
  workflows/
    back/
      debug-back.md
      implement-back.md
    front/
      audit.md
      design-ui.md
      implement-front.md
    shared/
      debug.md
      implement-feature.md
      memory-promotion.md
      plan-feature.md
      update-docs.md
```

## Onde cada coisa mora
- Pastas, nomes de arquivo e texto dos `.md` de `.ia/` em inglês. O que já existe em português é renomeado e traduzido. A resposta no chat e o plano entregue seguem o idioma do usuário.
- Vale para os dois lados: `shared`; nas skills também.
- Só de um lado: `back` ou `front`.
- Nome de biblioteca, comando ou pasta de uma tecnologia: `stacks/`.
- Agentes e workflows podem ficar em subpasta. O comando passa a aparecer com a pasta no nome, como `/shared:plan-feature`.
- Skills ficam em `skills/shared`, `back` e `front`; `.claude/skills/` tem um atalho por skill.
- O `implement-feature` escolhe o implementador pelo lado da tarefa.
- Projeto só de front não copia `back`, e o contrário.
