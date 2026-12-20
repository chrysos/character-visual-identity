---
name: character-visual-identity
description: Research, build, and reuse photorealistic character references for historical and biblical figures, real people, and fictional characters. Use for realistic interpretations of illustrated characters, facial and full-body reference sheets, aging studies, costume research, and visual continuity across scenes. Start with a realistic reference when developing a stylized version. Skip generic illustrations, standalone retouching, and biographies without a visual goal.
---

# Character Visual Identity

Respond in the user's language. Translate explanations and review notes as needed. Preserve the exact JSON keys, enum values, and script names used by the validators.

Trabalhe por projeto. Use a biblioteca indicada pelo usuário ou a existente no projeto. Se precisar criar uma, use personagens/<identificador>/ na área persistente do projeto. Em chat sem projeto use outputs/personagens/ e informe onde ficou. Nunca grave personagens na instalação global nem importe um rosto ou estilo de outro cliente sem autorização.

## Automatic mode

When the user requests automatic execution through portrait and full-body sheets, follow [Automatic mode](references/automatic.md) and run `scripts/automatico.py`. Treat the requested sequence as one stage unless the user explicitly requires intermediate approvals. Keep all research, validation and inspection gates. A technically reviewed portrait may guide a provisional full-body study within this run only. Never replace an approved identity or grant a waiver automatically.

## Padrão fotográfico comum

Em toda imagem realista, inclusive reutilizações, revisões e cenas coletivas, aplique o [protocolo de consistência fotográfica](references/fotografia.md). Pessoas de qualquer época devem parecer fotografadas pela mesma câmera contemporânea. Mantenha a qualidade de captura independente da idade, do período e da qualidade dos documentos. A certeza histórica de cada traço continua limitada pelas fontes.

## 1. Localizar a identidade e a fase

Para humanizar personagens ou interpretar representações estilizadas, siga [Humanização](references/humanizacao.md) antes da pesquisa. Separe o cânone, as evidências históricas e as escolhas de adaptação. Registre a tradução visual na [ficha](references/ficha.md).

Identifique a pessoa, eventuais homônimos, episódio, intervalo de datas, local e finalidade. Consulte o índice, o guia visual e as imagens aprovadas do projeto. Pergunte apenas pelo que muda a decisão e não puder recuperar. Para uma pessoa que se mudou, localize onde estava naquele episódio. Calcule idade como intervalo quando faltar o aniversário ou houver cronologias concorrentes.

Para reutilizar uma ficha visual já aprovada sem revisar a identidade, abra a imagem e siga para a cena. Aprovar uma foto histórica como fonte principal não dispensa a investigação das demais fontes. Se faltar o arquivo aprovado, recupere o original com acesso autorizado ou peça o arquivo. Não substitua uma identidade aprovada por uma recriação textual. Para uma fase inédita, parta da referência aprovada mais próxima e investigue as mudanças. Se a pessoa é nova, resolva a identidade antes de produzir a cena final.

## 2. Investigar e propor

Leia [Curadoria](references/curadoria.md) para pesquisas, revisões e decisões de luz. Para pessoas reais, busque fontes externas verificáveis, abra os originais acessíveis e inspecione visualmente as imagens. Siga limites de fontes e de uso. Declare lacunas e restrições. Para ficção, priorize o cânone fornecido, identifique a criação artística e pesquise o contexto real quando aplicável.

Para cada nova reconstrução ou revisão de fisionomia, execute a comparação de múltiplas referências descrita em Curadoria antes de gerar. Apresente a cobertura do acervo, a seleção por traço, as divergências e os ângulos sem evidência direta.

Antes da primeira geração realista de cada fase, inclusive para personagens fictícios, selecione e inspecione fotos reais de pessoas com idade e tom de pele semelhantes aos da fase retratada. Siga a seção “Referências reais de textura” do [protocolo fotográfico](references/fotografia.md). Reutilize a seleção já verificada nas cenas seguintes quando continuar adequada.

Preencha [Ficha por personagem](references/ficha.md) com evidências por atributo. Separe o que se sabe do que será fixado para reconhecimento. Preserve incertezas mesmo após aprovação. Havendo instrução de validação por etapas, apresente um ponto numerado por vez e aguarde confirmação antes do seguinte. Se o usuário já aprovou uma etapa, avance sem repeti-la. Se pediu só pesquisa, encerre na pesquisa.

### Personalidade e comportamento por fase

Antes de definir a aparência ou mudar a interpretação, faça a [pesquisa de comportamento](references/humanizacao.md#personalidade-e-comportamento). Registre na ficha as fontes e escolhas de atuação. Verifique em cada vista se expressão, postura e conservação do traje comunicam a intenção aprovada sem alterar a anatomia.

### Vestuário e acessórios

Antes de gerar, fixe a ficha de vestuário por shaVestuario na seleção e execute scripts/vestuario.py --selecao selecao.json. Revise por peça as vistas omitidas, ocultas e de fonte única. Na revisão, confira novamente a procedência e as imagens. Veja o protocolo de curadoria de vestuário para a migração de fichas antigas.

Para toda nova roupa, mudança de fase ou reutilização em cena, aplique [Curadoria de vestuário](references/vestuario.md) e a [ficha de peças](references/vestuario-modelo.json). Confira a cobertura das vistas pedidas. Reutilize a pesquisa aprovada quando ela cobrir a mesma variante. Antes de gerar, registre a seleção e confira cada peça novamente na candidata.

Para acessórios assimétricos, exija evidência direta por ângulo, lado anatômico e configuração antes de gerar. Aplique o protocolo de vestuário também às fichas antigas.

### Mapeamento facial vetorial

Para reconstruções com fotos, siga o [guia de mapeamento](scripts/mapa/guia.md) e use scripts/mapa/mapa.py antes da geração quando houver vistas comparáveis. Repita com cada candidata antes da aprovação. Compare projeções pelos dois critérios de escala, separe sombras de contornos e preserve particularidades sem idealizar nem exagerar. Entregue painel interativo e prévia da sobreposição. Identifique o que permanece incerto por pose ou qualidade do registro.

Meça em alturas relativas equivalentes as larguras aparentes das maçãs do rosto, bochechas e silhueta na altura da mandíbula conforme o guia de 66 pontos. Exclua cabelo e orelhas. Sinalize quando o pescoço impedir isolar a mandíbula. Compare as duas escalas antes de atribuir diferenças ao volume facial. Evite correção uniforme se o sinal mudar ou o desvio for comparável à incerteza de marcação.

Meça a largura visível do pescoço em três alturas e confira cada lateral. Diferencie limites da gola e da pele. Valide a curva sob o queixo nos cinco ângulos, inclusive no perfil, sem reduzir nem exagerar o volume. Preserve a anatomia fora do ajuste local. Compare versões no painel com pins e identifique o perfil inferido quando faltar fotografia lateral.

Em vistas comparáveis, meça também a separação horizontal do canto externo do olho à raiz e à borda posterior da orelha, posição da raiz em relação aos eixos oculares, altura, inclinação e contorno lateral até a mandíbula. Confronte as larguras da face em ambas as escalas. Não infira recuo em profundidade pela largura projetada. Registre limites e preserve os traços aprovados.

### Estatura e compleição por fase

Toda identidade completa inclui estudo de altura e compleição, ficha de rosto e ficha de corpo inteiro. Preencha a seção corporal de references/ficha.md. Respeite pedidos parciais e validações por etapa.

1. Pesquise primeiro medidas individuais, descrições contemporâneas e fotos de corpo inteiro datadas. Separe altura, peso, constituição, postura e proporções. Indique idade, unidade original, conversão, fonte e confiança para cada atributo. Não transfira peso entre fases. Se houver altura em outra fase adulta, use-a como referência identificada e justifique eventual diferença. Não deduza medidas exatas do rosto, de roupas volumosas ou de fotos sem escala.
2. Em mundos fictícios sem equivalente regional documentado, siga a convenção de Humanização. Nos demais casos, para cada atributo ausente, busque dados históricos verificáveis da região de nascimento e da geração da pessoa, compatíveis com sexo e idade retratada. Considere onde cresceu se diferente. Use a altura média desse grupo como valor de trabalho. Para compleição, use dados corporais regionais independentes da estatura ou, na ausência deles, adote constituição mediana e proporções naturais como convenção visual. Para crianças e adolescentes, use dados da idade correspondente. Não invente peso.
3. Documente amostra, local, época, faixa etária, fonte e limitações. Se faltar série local, amplie para região ou período comparável e explique a aproximação. Sem média defensável, identifique o padrão provisório como decisão artística sem atribuir a ele uma estatística. Preserve medidas individuais confiáveis. A aprovação não transforma estimativas em fatos.

## 3. Construir a base realista

### Identidade facial fixada por fase

Ao receber aprovação do rosto completo, manter o arquivo original sem alterações. Registrar na pasta da fase `matriz-facial.json` com arquivo relativo, sha256, versao, vistas, grupos de traços, pontos por vista em pixels e alertaPx justificado para a escala. Usar número finito positivo de até 5% da menor dimensão de uma vista da matriz (largura inteira da prancha dividida pelo número de vistas, arredondada para baixo, ou altura, o que for menor). Esse teto de segurança não é tolerância recomendada. Se excedido, rever a medição sem alterar silenciosamente a matriz aprovada. Criar seleção e ficha de revisão locais. Abrir a ficha antes de cada uso. A matriz prevalece sobre versões parciais, inclusive em caso de recorrência de textura. Manter fontes históricas para conferência e pesquisa. Só mudar a identidade com autorização explícita.

Para nova prancha da mesma fase, trabalhar sobre a matriz integral como base visual. Preservar enquadramento e pose por vista. Limitar alterações aos atributos solicitados. Para luz, preferir ajuste fotométrico que mantenha a geometria. Se a ferramenta só permitir regeneração, explicitar o risco de variação. Não substituir a referência aprovada por uma candidata. Em cena com outra pose, seguir [Cenas em pose livre com matriz](references/integridade.md#cenas-em-pose-livre-com-matriz). Confrontar a matriz integral com a cena e registrar cada grupo por enquadramento, sem alinhar coordenadas entre poses distintas.

Não herdar matrizes de pastas superiores ou de diretórios de imagens. Seguir [Vínculo da fase e anatomia](references/integridade.md#vínculo-da-fase-e-anatomia) para conferir os nove grupos em cada vista facial, inclusive na primeira geração. Quando houver matriz, declare o caminho relativo em `matriz` nos dois JSON. Na seleção, fixe também `shaFichaMatriz` com o SHA-256 do JSON da matriz. Na revisão, `shaMatriz` continua sendo o SHA-256 da imagem aprovada. Na seleção, usar o arquivo aprovado em identidade e no anexo de tipo matriz, inspecao identidade, regioes vazias. Em revisão da prancha, preencher shaMatriz, pontos da candidata medidos independentemente e parecerFacial[vista][grupo] com [estado, justificativa]. Nunca copiar coordenadas da matriz para a candidata. O script verifica integridade, escala uniforme, rotação e translação, sinalizando desvios residuais em pixels da matriz. Rever manualmente pálpebras, nariz, boca, assimetrias, implantação, orelhas e transição do pescoço mesmo abaixo do limiar. Não alegar identidade garantida nem aprovação automática. Se houver divergência, marcar como diagnóstico e voltar à matriz.

### Prevenção antes de enviar as imagens

Para retratos realistas, executar `python3 <skill>/scripts/prevenir.py selecao.json` antes de gerar. Copiar `references/selecao-modelo.json` por tentativa. Conferir a lista efetiva, hashes SHA-256 e limite do gerador. Código 2 ou erro exige rever a seleção. O script confere declarações, sem avaliar pixels. Conservar o pedido exato, as entradas ordenadas e o resultado da conferência no projeto.

1. Abrir as referências de identidade para consulta. Examinar cada anexo a 100% e 300%. Marcar limpa apenas a amostra útil livre de artefatos que possam contaminar o resultado. Em foto histórica distinguir desgaste de anatomia. Usar tipos historica, geometria, detalhe, sintetica ou foto_real. Somente foto_real com fonte, nitidez, idade, luz e tom compatíveis pode cobrir regiões de pele. Uma foto pode cobrir várias regiões verificadas. Não contar uma boca como referência da testa. Se faltar espaço, substituir anexos redundantes e registrar a decisão.
2. Em recorrência de textura, registrar as regiões em recorrencias e excluir retratos sintéticos auxiliares do envio. Quando houver identidade facial fixada, manter a matriz integral aprovada como entrada primária. Nunca substituí-la por contorno, descrição ou outra versão. Separar avaliação de pele da geometria. Manter todas as decisões em preservar, inclusive a cor pesquisada. Se a identidade ficar sem suporte, rever o plano antes de gerar.
3. Pedir detalhe compatível com a escala do rosto, transições suaves de luz e variações discretas locais. Evitar pedir poros individualmente visíveis em toda a pele. Manter o catálogo de defeitos como roteiro de inspeção. Não repetir uma lista de padrões no texto de geração.
4. Comparar com a tentativa anterior em resolução nativa e na mesma escala facial. Manter ângulos, enquadramento e luz. Para investigar uma causa, variar um fator por teste e registrar o que não puder ser controlado. Uma melhora isolada não demonstra causalidade. Repetir a regressão completa sem retoque. Se falhar, preservar a candidata como diagnóstico.

### Continuidade nas cinco vistas

Siga [Geometria](references/geometria.md). Antes de gerar, fixe uma prancha de referência com as mesmas poses, marcos por vista e amostras dos atributos assimétricos. Conferir o lado, todas as vistas aplicáveis e a unicidade da correspondência no destino. Marcos apagados ou ambíguos ficam pendentes. Primeiras pranchas exigem revisão manual das cinco vistas. Execute geometria.py na candidata, também integrado à regressão. Examine deslocamentos e oclusões em cada lado. Nenhum teste 2D certifica anatomia oculta ou rotação exata.

### Controle fotográfico obrigatório

Antes da geração, registre em fotografia uma referência fixa da mesma cena, vista e escala e amostras fora da alteração. Em cada coluna da prancha alinhada, marque dois materiais distintos do sujeito. Fundo não conta. Em retoques locais registre parecerArea na revisão. Siga [Medições regionais](references/fotografia.md#medições-regionais). Execute fotometria.py na revisão. A regressão também executa esse teste. Não promova candidatas sucessivas a padrão. Alertas impedem aprovação automática e exigem inspeção. Uma ficha sem par comparável exige parecer manual.

### Autocomparação e dispensas

Nunca valide uma candidata contra ela mesma ou uma cópia regravada, redimensionada ou com brilho alterado. Em gerações novas na mesma grade, a triagem detecta uma curva global de luminosidade exata e não decrescente, comum aos canais RGB e com alfa preservado. Compressão com perdas ou mudanças combinadas exigem inspeção visual. Confira os avisos de duplicação entre colunas, anexos e consultas. Duas escalas da mesma imagem contam como uma única origem. Só a base imediata ou as bases comprovadas de [retoques sucessivos](references/preservacao.md#retoques-sucessivos) podem dispensar a triagem aproximada. Para continuar uma edição, vincule revisaoAnterior e shaRevisaoAnterior em correcao, preservando a matriz original. Execute a regressão completa para verificar todos os pixels externos. Antes de recorrer a primeira prancha, captura sem par, ausência de continuidade, vista oculta, traje sem referência ou escopo livre, siga [Dispensas](references/dispensas.md). Vincule cada exceção à evidência de aprovação, fase, plano e destino exclusivo. Sem registro, preserve a pendência. Um controle de laboratório não é aprovação de produção.

### Integridade entre seleção e revisão

Execute prevenir.py antes da geração e guarde o hash da seleção na ficha da fase. Compare esse registro com shaSelecao antes de aceitar a revisão. regressao.py repete a pré-validação e exige a mesma matriz. Use apenas referências de recorte já vinculadas na seleção. Para pareceres manuais siga [Integridade](references/integridade.md). Se houver bloqueio, preserve o registro anterior e investigue a divergência antes de migrar.

### Preservação obrigatória

Antes de gerar, fixe todos os atributos aprovados da fase em preservar. Siga [Preservação](references/preservacao.md) e arquive a seleção com seu hash. Para qualquer correção localizada, inclusive em candidata, use operacao local. Não amplie a região depois de ver o resultado. Se a edição mudar qualquer pixel externo, bloqueie a entrega. Confira também as mudanças dentro da área. Toda revisão deve referenciar a seleção original.

### Encerramento por escopo

Quando o usuário aceitar a imagem e pedir uma última correção local, conservar a versão aceita como base. Encerrar as tentativas nos atributos aprovados. Limitar a edição à área indicada, guardar a máscara e comparar pixels com a base fora dela. Se houver mudança externa, isolar a correção antes de entregar. Para íris, conferir os dois olhos e a porção visível no perfil, preservando pupilas, reflexos, pálpebras e direção do olhar. Registrar como retoque local. Não transformar a aceitação editorial em garantia histórica. Ao iniciar outra pessoa, abrir ficha independente e pesquisar novamente as características individuais.

### Regressão visual obrigatória

Antes de cada geração, inclusive do zero, ler `scripts/regras.json` e rever as falhas anteriores do personagem. Incorporar as prevenções ao pedido. Pesquisar a cor dos olhos individualmente, citando fonte e data. Separar descrição documentada, extrapolação para outra idade e escolha editorial. Nunca generalizar uma cor ou exigir uniformidade sem evidência.

Para cada defeito novo, acrescentar uma chave permanente ao catálogo com região, prevenção e critério de reprovação. No projeto, arquivar o original imutável, o recorte do defeito, o exemplo aceitável com fonte e escopo e o parecer por vista. Conservar os casos antigos. Referências reais de textura devem corresponder a idade, região facial e tom. Exemplos parciais só servem para diagnóstico.

Após gerar, copiar `references/revisao-modelo.json` para o projeto, substituir os campos e usar caminhos relativos ao JSON. Registrar SHA-256 dos arquivos e coordenadas [x,y,largura,altura] em pixels da imagem nativa. Para cada regra, fornecer referencia [arquivo,retângulo,fonte e limite] e por vista [retângulo,parecer,motivo]. Começar com pendente. Conferir todos os pareceres, inclusive os de vistas adicionais. Usar justificativas específicas e recortes distintos conforme [Qualidade das evidências](references/integridade.md#qualidade-das-evidências). Manter recortes e marcos dentro da coluna correspondente. Para regiões invisíveis, seguir [Vistas e oclusões](references/integridade.md#vistas-e-oclusões) e documentar cada dispensa por vista. Executar `python3 <skill>/scripts/regressao.py revisao.json` com ImageMagick 7. Inspecionar o HTML a 100% e 300% em todas as vistas, inclusive boca, pelos e transições. Registrar conforme, falha ou inconclusivo e executar novamente. Quando o HTML exibir o código, conferir a imagem e os pareceres manualmente e seguir [Confirmação dos pareceres](references/integridade.md#confirmação-dos-pareceres) para registrar a inspeção com `--confirmar CODIGO`. Nunca confirmar automaticamente. O programa verifica registros, a avaliação visual é humana. Código 2 ou erro bloqueia a apresentação como resultado validado. Mostrar falhas apenas em diagnóstico identificado. Código 0 ainda exige aprovação editorial.

Preservar a saída bruta antes de qualquer tratamento. Criar outro registro para cada retoque, com hash do original e da derivação e descrição da intervenção. Nunca creditar ao gerador um acerto obtido por retoque. Repetir todas as verificações mesmo quando só um atributo mudou.

Manter na ficha de cada fase uma tabela cumulativa de atributos preservados com valor, referência visual por atributo, fonte, decisão do usuário e exceções. Antes de gerar, carregar as referências aprovadas e enumerar explicitamente o que permanece e o que pode mudar. Uma candidata recente não substitui a referência. Após gerar, comparar cada atributo com sua própria referência nas vistas disponíveis. Registrar diferenças, inclusive de cor sob luz equivalente. Só alterar a ficha por decisão explícita e preservar o histórico. Adicionar ao JSON uma entrada em preservados por atributo, com referência, parecer e motivo. Omitir apenas atributos ainda sem decisão. Na primeira prancha sem matriz, recorrências ou atributos fixados, usar `preservar: {}` na seleção e `preservados: {}` na revisão bruta. Exigir a dispensa registrada de primeira prancha e manter a revisão anatômica.



Priorize a fidelidade anatômica acima da estética. Preserve volumes e assimetrias visíveis, gordura subcutânea, flacidez, bochechas, projeção do queixo, papada, largura e comprimento aparente do pescoço. Evite afinar, rejuvenescer, esculpir a mandíbula ou corrigir particularidades individuais. Distinga os efeitos da pose, gola, iluminação e perspectiva.


Use o gerador de imagens disponível. Prepare uma lista dos arquivos reais que entrarão na geração e do papel de cada um. Priorize identidade aprovada, depois evidências da fase, figurino e luz. Use fotos reais desde a primeira geração para inspeção. Registre os recortes regionais em consulta no JSON, separados de anexos. Apenas anexos são enviados e contam no limite. Em recorrência, nunca enviar macros de textura. A referência de identidade continua obrigatória e separada. Rotule os papéis no pedido ao gerador. Uma pessoa fotografada para exemplificar a luz nunca fornece o rosto. Não diga que anexou referências apenas descritas. Se faltar a ferramenta, entregue a ficha e sinalize que falta gerar a imagem.

Na geração, anexe a foto principal e as fontes complementares independentes que de fato esclarecem os traços em dúvida, dentro dos limites e autorizações do projeto. Especifique quais características cada foto sustenta e o que ignorar. Se a ferramenta limitar anexos, priorize os ângulos relevantes e registre as demais como consulta. Se só houver uma vista útil, declare quais vistas serão inferidas.

Para reconstruções históricas, mostre a pessoa como seria vista presencialmente naquele momento. Use o retrato antigo para anatomia e vestuário. Recrie a luz, as cores, o volume e a presença da pessoa a partir do ambiente real. Consulte o teste de presença em Curadoria.

Comece com uma única ficha fotográfica em cinco vistas, mesma pessoa, idade, expressão neutra e atenta, mesma escala, altura dos olhos e luz legível. Evite distorção de grande angular, embelezamento e pele plástica. Não invente cicatrizes para diferenciar pessoas reais. Descreva sinais reconhecíveis pela combinação de traços sustentados. Para revisar, edite a imagem exata criticada, alterando somente o solicitado. Depois da validação facial, complete o corpo, proporções, postura e vestuário na etapa corporal. Uma ficha de rosto não aprova o corpo.

Para padronizar as fichas, use na ordem perfil esquerdo (90°), três quartos esquerdo (45°), frente (0°), três quartos direito (45°), perfil direito (90°). O lado é anatômico. Para figurino completo, acrescente costas (180°) como sexta vista. Declare escopo e vistas na seleção e revisão. Escopos válidos incluem rosto, corpo, figurino completo, cena e detalhe. Os dois últimos têm enquadramento livre. Em matrizes antigas, registre em mapaMatriz na revisão a correspondência de cada nome antigo com a vista anatômica verificada. Identifique novos ângulos como reconstruções até aprovação. Confira costas na revisão do traje. Verifique a rotação pela visibilidade da face oposta, nariz e orelhas. Se a fonte tiver outra pose, conserve uma comparação separada nessa pose. Não espelhe traços assimétricos. Nas cenas, varie o ângulo conforme a narrativa, preservando identidade e proporções.

Após validar rosto e estudo corporal, gere uma prancha separada de corpo inteiro nas cinco vistas, acrescentando costas para figurino completo, usando o rosto aprovado como referência visual. Cabeça e tronco giram juntos, postura natural, braços relaxados, pés e topo da cabeça visíveis, roupa e calçado da fase, câmera nivelada sem distorção. Confira escala da cabeça, ombros, tronco, membros e silhueta. Compare personagens sobre a mesma linha de chão e escala vertical comum, descontando saltos e acessórios. Registre altura de trabalho e trave proporções aprovadas para reutilização. Valide o corpo separadamente do rosto.

## 4. Conferir, aprovar e reutilizar

Antes de apresentar para aprovação, compare obrigatoriamente as silhuetas na vista de pose mais próxima, alinhando olhos e escala por uma distância facial comum sem deformar as imagens. Confira têmporas, bochechas, mandíbula, queixo, curva submentoniana e transição até a gola nos dois lados. Registre desvios e limites das vistas inferidas. Corrija idealizações antes da entrega.


Antes da entrega, execute a comparação de nitidez e a validação regional de pele, poros e pelos do protocolo fotográfico em cada vista. Compare cada ângulo com as fontes selecionadas para cada traço. Confira se marcas do suporte viraram pintas, se assimetrias reais foram suavizadas ou se a versão absorveu a idade de uma foto auxiliar. Confira também se as cores resultantes correspondem às fontes textuais. Registre o que mudou e o que segue incerto. Examine contorno, linha do cabelo, olhos, nariz, boca, orelhas, mandíbula, assimetrias, pele e expressão. Confirme idade aparente, anatomia, proporções, materiais, coerência de sombras e ausência de anacronismos. Refaça desvios relevantes antes da entrega. Mostre diferenças residuais e limites de certeza. Identifique a imagem como reconstrução artística, inclusive se parecer fotografia de época.

Antes de fixar pintas, cicatrizes ou outras marcas individuais, exija confirmação em pelo menos duas fontes independentes, com posição anatômica e aparência compatíveis. Considere espelhamento, pose, idade, luz e danos no suporte. Cópias do mesmo registro não contam como fontes independentes. Se houver dúvida, registre a incerteza e omita a marca sem apagar poros, penugem ou variações naturais da pele. Verifique todos os ângulos.

Apresente sempre cada versão junto das referências de identidade em uma comparação visual lado a lado na própria resposta. Identifique a fonte principal, as complementares e a reconstrução. Alinhe os olhos e aproxime a escala facial sem deformar os originais. Preserve a versão completa com todos os ângulos e sinalize vistas inferidas. Se a reprodução for restrita, forneça o link da fonte e explique a limitação.

Guarde candidatas separadas. Após aprovação explícita, registre a versão e o escopo aprovado no índice, preserve as anteriores e confira se os links e arquivos abrem. Se surgir evidência conflitante, apresente a divergência e proponha uma revisão sem substituir a versão vigente. Aprovação editorial nunca aumenta a confiança histórica.

Para cada cena, carregue a referência realista aprovada da fase como entrada visual do gerador. Fixe os traços e adapte expressão, roupas e luz ao acontecimento. Em cenas coletivas identifique cada pessoa e posição, evitando mistura de rostos. Gere cartum, caricatura ou outro estilo somente a pedido, como derivação separada da base realista aprovada. Nunca use a derivação como fonte histórica ou matriz de envelhecimento.

## Testes de distribuição

Siga [TESTES.md](TESTES.md) para conferir o pacote com dados sintéticos locais. Mantenha ensaios com acervos de personagens fora da distribuição.

### Enquadramentos e revisão entre versões

Para escopo `detalhe` ou `cena`, declare vistas com nomes únicos e dispensa escopo_livre. Se houver matriz aprovada, compare cada enquadramento com a matriz integral. Mesmo na primeira geração sem matriz, mantenha os nove grupos, justifique e aprove cada oclusão, com pelo menos um grupo anatômico visível por enquadramento. Use recortes distintos também entre enquadramentos. Não simule uma prancha alinhada.

Nas pranchas, rejeite vistas uniformes. Confira a escala horizontal dos marcos extremos quando a distância horizontal na referência atingir 40 px (tolerância de 3%). Abaixo disso, confira a largura manualmente. Na fotometria, o fundo é informativo, salvo quando a chave `fundo` está em `preservar`. Em retoques locais todo pixel externo continua protegido.

Ao ampliar o catálogo, acrescente novas chaves e mantenha as anteriores intactas. Cada inspeção histórica continua vinculada às regras de seus casos. A revisão corrente deve contemplar todas as regras atuais. Alterar ou excluir uma regra histórica exige nova revisão.

### Hair review

For visible hair, include the approved target under preservar.cabelo and follow [Hair review](references/hair.md) before generation and in each review, including full-body views. A prior approval cannot substitute for this check. Reject recurrent wig artifacts even when the reference contains them.

Independently check repeated tufts, local flow and spacing for each angle. Inspect the texture measurements in the regression report. Follow the low-resolution rule in references/hair.md. Never transfer blond contrast thresholds to black hair or use color alone as proof of realism.
