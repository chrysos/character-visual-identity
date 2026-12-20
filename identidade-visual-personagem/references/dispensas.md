# Autocomparação e dispensas

Um arquivo idêntico à candidata não comprova fidelidade. Na revisão completa, verifique os anexos, consultas e referências fixadas. Fotometria e geometria rejeitam também PNGs regravados com pixels RGBA iguais. Os testes de igualdade usam as rotinas comparar diretamente, sem gerar parecer de produção. Uma cópia com pixels modificados ainda requer inspeção da origem.

## Cópias visuais

A pré-validação compara anexos e consultas entre si, pranchas de referência alinhadas coluna a coluna dentro de cada arquivo e vistas da matriz. A revisão completa também compara as colunas da candidata entre si e a imagem integral com cada referência fixada. O vestuário compara imagens locais de grupos diferentes. URLs são verificadas pelos dados declarados, sem baixar imagens.

A igualdade exata sempre bloqueia. Em uma imagem nova ou em comparação com uma fonte diferente da base, preservar pelo menos 99,9% dos valores de cada canal já gera alerta. A exceção à triagem aproximada só vale para um retoque de mesmo tamanho contra a base imediata ou uma base anterior do [histórico verificado](preservacao.md#retoques-sucessivos), com operação local, tipo retocada e hash original correspondente. Na revisão completa, a preservação exige mudança dentro da área e nenhum pixel externo alterado. Executar a fotometria ou a geometria isoladamente não substitui esse controle.

A triagem usa amostras RGBA de 96 e 256 pixels por lado. Além de comparar a cor média e os desvios por pixel, verifica a semelhança dos detalhes locais após descontar a média da vizinhança. Procura deslocamentos de até três pixels na amostra de 256 e inversão horizontal. Esses limites são experimentais. A classificação indica suspeita de cópia e não certifica independência das fontes.

Confira as origens antes de rever uma seleção bloqueada. Fundos dominantes e perfis naturalmente simétricos ainda podem causar alertas indevidos. Recortes, compressão forte, alterações de cor e deslocamentos maiores podem escapar.

## Quando falta uma comparação

Use somente decisões já autorizadas e documentadas para o caso concreto. Não invente aprovação, nem use justificativa genérica para substituir uma busca pendente. Primeiro tente obter a referência. Use a mesma decisão em várias verificações se ela realmente cobrir cada caso. Não inclua mensagens inteiras nem dados pessoais desnecessários na evidência. A aprovação editorial continua separada.

| Código exato | Situação |
|---|---|
| primeira_prancha | Não há prancha anterior de mesma configuração. Registrar o que foi aprovado anteriormente e por que não cobre o novo conjunto. |
| sem_par | Nova captura sem referência fotográfica alinhada. Inaplicável a retoque local. |
| sem_continuidade | Nenhum contraste de materiais apropriado para testar a continuidade. Registrar inspeção alternativa. |
| oclusao_geometrica/Nome/Vista | Oclusão documentada de uma vista de um teste específico. |
| sem_amostra_geometrica/Vista | Nenhum teste de continuidade aplicável à vista inteira. Registrar revisão visual substituta. |
| escopo_livre | Cena ou detalhe genuíno fora das cinco vistas. |
| sem_referencia | Retrato ou roupa genérica sem traje identificador. Não vale para figurino completo. |
| oculta/Peça/Vista | Substituir pelo nome exato e vista anatômica, como oculta/Colete/costas. A oclusão deve estar demonstrada na evidência. |

1. Fixe a seleção, inclusive fase e destino (caminho da candidata relativo à seleção, único por versão). Use justificativas específicas com pelo menos duas palavras diferentes, dez letras no total e quatro letras distintas. Cada correção local deve ficar em uma coluna e no máximo metade da imagem. Para áreas desconectadas, preserve a base e compare uma região por vez. Não reclassifique uma correção como nova captura.
2. Execute python3 scripts/dispensas.py selecao.json para obter o identificador do plano. Ele considera todo o JSON da seleção exceto dispensas. Guarde em um arquivo separado um registro como o exemplo, uma entrada por código aplicável. Evidências são relativas a esse registro.

    {
      "plano": "identificador calculado",
      "decisoes": {
        "primeira_prancha": {
          "estado": "aprovada",
          "motivo": "A matriz anterior contém apenas três vistas",
          "evidencia": "decisao-da-fase.md",
          "shaEvidencia": "SHA-256 do documento da decisão"
        }
      }
    }

3. Na seleção, inclua dispensas com arquivo relativo à seleção e sha256 do registro. Use shasum -a 256 para os arquivos. Fixe shaSelecao após essa inclusão. Execute prevenir.py e regressao.py como de costume. A revisão deve apontar ao destino registrado. Nos modos manuais mantenha também os pareceres estruturados. Não sobrescreva o destino para aprovar nova tentativa.
4. Registre alterações em nova seleção. Não migre fichas antigas atribuindo aprovações retroativas. O vínculo detecta alterações dos arquivos fixados, mas não comprova autenticidade, conteúdo da decisão, existência de versões anteriores nem substituição do conjunto inteiro. Revise a autorização e o histórico em fonte independente.
