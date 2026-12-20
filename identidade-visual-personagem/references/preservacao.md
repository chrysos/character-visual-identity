# Preservação de atributos

Em selecao.json, registre em preservar pares de atributo e valor aprovado com referência e versão. Traga todos os itens vigentes da ficha, inclusive luz, cor e assimetrias. Use operacao nova para novas pranchas. Para correção local, use operacao local com correcao como no exemplo abaixo. Requer Pillow e PNG estático RGB ou RGBA de 8 bits.

    {"operacao":"local","correcao":{"alvo":"borda da faixa","base":"base.png","shaBase":"SHA-256 do arquivo","area":[1090,285,1255,395]}}

A área é uma máscara retangular em pixels [esquerda, topo, direita exclusiva, inferior exclusiva] desde o canto superior esquerdo. Marque a menor região suficiente antes da geração. Use uma etapa por região desconectada. Confira se a caixa não libera partes indevidas. Salve a seleção por versão, execute prevenir.py e registre antes da edição o hash SHA-256 da seleção na ficha da fase. Não sobrescreva o plano nem a base.

Na revisão, indique selecao e shaSelecao, conferindo o hash contra o registro anterior. Caminhos relativos a cada JSON. Repita cada chave de preservar em preservados no formato [valor original completo, status, observação verificável]. Para edição local use tipo retocada, original igual à base e shaOriginal igual a shaBase. Arquive a geração bruta separadamente. Para novas pranchas use bruta e confira cada atributo visualmente.

Execute python3 scripts/preservacao.py revisao.json para diagnóstico e regressao.py para a revisão completa. Código 2 bloqueia. Fichas antigas precisam ser migradas. O diagnóstico local exige alguma alteração interna e zero diferenças externas. Não realinhe ou normalize arquivos para passar. A medição acima de 10 é descritiva. Não há tolerância. Quando houver alterações fora, descarte a candidata ou isole a edição autorizada e repita o teste.

O hash vincula os arquivos declarados. Não autentica a escolha da base ou da área. A lista inicial ainda requer conferência com a ficha aprovada. Uma declaração conforme não prova identidade, intenção ou qualidade visual. Não aprove uma edição apenas pela igualdade externa. Documente ensaios retrospectivos separadamente.

Na primeira prancha sem decisões anteriores, informe explicitamente `"preservar": {}` na seleção e `"preservados": {}` na revisão. Exige operação nova, geometria "primeira prancha", dispensa documentada correspondente, ausência de matriz, correção e recorrências e imagem bruta. Se já existem decisões, registre-as mesmo na primeira prancha. Não omita os campos. Permanecem as exigências de fontes, avaliação por vista e demais dispensas aplicáveis.

## Retoques sucessivos

Em cada etapa use uma nova seleção, revisão, imagem de destino e registro de dispensas. Mantenha a mesma fase, escopo, vistas, matriz, referência de identidade e referências fixas de fotografia e geometria. Conserve as decisões anteriores em preservar. A base de edição é a saída do retoque imediatamente anterior. Não atualize a matriz para essa saída.

Depois de inspecionar e confirmar a revisão anterior, guarde o JSON da revisão, seu arquivo .inspecao.json, o plano, as evidências e as imagens sem alterações. Na seleção seguinte, use caminhos relativos ao novo plano. Exemplo com valores de hash a substituir pelos reais antes da pré-validação.

```json
{
  "fase": "Fase A",
  "operacao": "local",
  "destino": "retoque-02.png",
  "correcao": {
    "base": "retoque-01.png",
    "shaBase": "SHA-256 da saída 01",
    "revisaoAnterior": "revisao-01.json",
    "shaRevisaoAnterior": "SHA-256 do JSON de revisão 01",
    "alvo": "Acabamento da faixa",
    "area": [440, 136, 450, 146]
  }
}
```

Na revisão 02, original e shaOriginal correspondem à base 01. A nova inspeção continua obrigatória. Para uma terceira edição indique apenas a revisão 02 e sua saída. O programa percorre os vínculos até a primeira base, verifica a preservação em cada etapa e rejeita arquivos divergentes, falta de inspeção ou mudanças de referência. Valide com prevenir.py antes de editar e com regressao.py depois. O controle isolado de pixels não substitui essa sequência.

Sem histórico, a comparação aproximada continua ativa contra a matriz quando ela não é a base imediata. Com histórico válido, apenas as imagens comprovadamente usadas como bases são dispensadas dessa comparação. Uma cópia de pixels idênticos continua bloqueada. Cada máscara autoriza alterações somente na respectiva etapa. O registro de inspeção não autentica o revisor nem concede aprovação editorial.
