# Curadoria de vestuário e acessórios

Antes de vestir um personagem, delimite fase, ocasião, variante e enquadramento. Separe roupa comum de traje identificador. Para uma roupa genérica sem compromisso documental, registre a escolha como artística. Para um traje de referência, pesquise o conjunto e cada peça distintiva, incluindo acessórios, mesmo em um retrato. Uma imagem gerada serve para comparar versões, nunca para corroborar a própria fidelidade.

## Evidência visual

1. Priorize originais da fase. Para história, compare registros datados da pessoa com acervos de indumentária do período. Para ficção, compare pranchas, quadros e cenas oficiais. Produtos licenciados ajudam a explicar volume e montagem. Não deduza tecido pelo brilho de plástico. Identifique adaptações e conflitos.
2. Abra as imagens e identifique a vista de cada uma. Conte por origem. Um recorte, imagem espelhada, republicação ou outro ângulo da mesma peça física continua no mesmo grupo. Registre URL ou arquivo, autor ou acervo, episódio, quadro ou vista, observação e limite. Várias páginas do mesmo produto não constituem múltiplas confirmações.
3. Para cada peça identificadora, cruze pelo menos duas origens visuais distintas. Separe cor, corte, comprimento, sobreposição, fechamento, desenho, inscrições, fixações, textura e comportamento em movimento. Verifique a lateral pelo corpo de quem veste. Conferir frente, lateral e costas conforme o enquadramento, inclusive os detalhes visíveis só de perfil. Uma vista traseira não substitui a frente.
4. Distinguir observado, inferido, divergente e desconhecido por detalhe. Quando houver lacunas, buscar novas fontes e delimitar a hipótese. Nunca inventar outra origem para passar na verificação. Sem cobertura suficiente, apresentar diagnóstico e identificar qualquer adaptação autorizada como tal. Aprovação artística não transforma hipótese em documentação.

## Continuidade bilateral

Em pranchas, pesquise ambos os perfis e ambos os três quartos além da frente. Para figurino completo, inclua costas e confira costuras e amarrações. Compare as duas bordas de faixas em cada vista. Quando o tecido passa sobre a orelha, mantenha a borda contínua sobre o pavilhão, sem abrir um recorte para expor a orelha. Distinguir instrução do usuário de detalhe visível na fonte.

## Lateralidade

Classifique cada peça com assimetrica (true ou false), considerando também a maneira de usar. Para true, declare variante na peça e em cada observação, incluindo emblema e posição. Liste todas as vistas solicitadas com nomes exatos (frente, três quartos esquerdo, perfil esquerdo ou equivalentes direitos). Use o lado anatômico. Registre direta como true apenas após ver a peça legível naquela vista. Guarde comparações indiretas com direta false. Espelhamento, oclusão do detalhe, ângulo aproximado e variante diferente não cobrem uma lacuna. Busque a fonte exata e suspenda a geração se faltar.

Confira a projeção ao girar a cabeça. Compare ancoragem, largura aparente, rebites visíveis e passagem do tecido junto à orelha. Uma placa frontal não deve migrar para a têmpora para manter o símbolo legível.

## Antes e depois da geração

Copie vestuario-modelo.json para a fase. Registre as fontes inspecionadas em fontes. Use o mesmo grupo para imagens derivadas. Em pecas liste as vistas necessárias e observações específicas com o identificador da fonte. Em decisoes detalhe ajustes, incertezas e o que manter. Em selecao.json declare vestuario como caminho relativo desse arquivo. Se não há figurino de referência, declare um objeto com apenas o campo sem_referencia e uma justificativa específica. Não use essa saída para roupa canônica ou histórica. Ao migrar seleções antigas, preencha o campo antes de reutilizá-las.

Execute python3 scripts/vestuario.py caminho/vestuario.json. A conferência também integra prevenir.py. O código 2 indica documentação incompleta. O programa verifica o registro declarado. Cabe ao responsável conferir procedência, imagens, divergências e aprovação da proposta. Não confundir imagens consultadas com anexos enviados ao gerador. Se houver limite de anexos, priorize identidade e vistas complementares das peças em risco.

Depois de gerar, compare a candidata com os originais na mesma orientação. Confira lado, número e posição dos fechos, direção dos símbolos, continuidade das costuras, nó, volume e contato com cabelo e corpo. Registre por peça e vista o que confere, diverge ou não é visível. Confira também se rosto, idade e proporções foram preservados. Não apresente um item inferido como validado.

## Registro verificável

1. Em fontes, registre a localização original, grupo de procedência, quadro ou página, limitações e inspeção. Para arquivo local, resolva o caminho a partir da ficha de vestuário e preencha sha256 com o resultado de shasum -a 256 aplicado ao arquivo. A comparação usa o conteúdo dos arquivos, inclusive quando foram renomeados. Uma imagem recortada, reexportada ou obtida de outro site exige revisão humana e o mesmo grupo da fonte original.
2. Para URL, use o endereço canônico do quadro. O script compara host, caminho e parâmetros, descartando fragmentos e rastreadores conhecidos. Identifique ângulos da mesma publicação pelo localizador. Não conte a mesma URL em grupos distintos. O validador não comprova acesso, autoria ou conteúdo remoto. Não baixe material para contornar restrições de exibição.
3. Em cada peça, declare vistas visíveis por lado anatômico, mesmo para roupa simétrica. Para partes fora do enquadramento, use ocultas como objeto, por exemplo {"costas":"Bolso restrito à frente do colete"}. Não confunda ausência de pesquisa com oclusão. Revise cada justificativa. Se a peça não aparece em nenhuma vista, retire-a da lista de peças visíveis e registre a razão na ficha.
4. Registre direta como true ou false em cada observação. Uma fonte indireta pode ajudar a interpretar o detalhe, mas não atende à cobertura. Para peça assimétrica exija a variante idêntica. Se houver variante na peça simétrica, ela também precisa corresponder. A evidência da placa não confirma a orelha encoberta pelo cabelo. Registre a decisão artística separadamente.
5. Por peça, exija duas origens independentes entre as vistas solicitadas e pelo menos uma observação direta em cada vista visível. O relatório destaca fonte_unica. Nesse caso, declare a limitação, procure confirmação para detalhes em disputa e não descreva a vista como corroborada. Uma seleção de figurino completo exige ficha. Para retrato sem traje identificador, use sem_referencia com motivo real.
6. Após a inspeção, calcule o SHA-256 da ficha final e registre em shaVestuario no arquivo de seleção antes de fixar shaSelecao. Use python3 scripts/vestuario.py --selecao selecao.json para a verificação completa. O modo com apenas a ficha é um diagnóstico parcial sem confronto com a prancha. prevenir.py e regressao.py conferem a seleção e a ficha. O código 2 bloqueia a entrega. Ao migrar, duplique a ficha histórica, confira novamente os itens ausentes e registre novos hashes. Preserve os originais.
