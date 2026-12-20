# Integridade entre seleção e revisão

1. Fixe em selecao.json todos os anexos e consultas com os hashes dos arquivos. Se houver matriz, informe matriz e shaFichaMatriz (SHA-256 do JSON, incluindo os marcos e tolerâncias). A imagem apontada pela matriz e o anexo de identidade devem ter o mesmo hash. Execute python3 scripts/prevenir.py selecao.json. Guarde a seleção e seu hash antes de gerar. Use shasum -a 256 para calcular os hashes.
2. Em revisao.json indique selecao e shaSelecao. Informe matriz apontando ao mesmo arquivo da seleção e shaMatriz com o hash da imagem, quando aplicável. Caminhos são relativos ao JSON em que aparecem. Referências de recortes em casos devem vir dos anexos, consultas, base da correção ou referências fixadas da fotometria e geometria. Não aponte para uma imagem avulsa.
3. Para fotografia sem par, preencha parecerFotografico com ["conforme", "Descrição da observação"]. Para primeira prancha, preencha parecerGeometrico com um objeto com as cinco vistas como chaves e um par [estado, justificativa] por vista. Se a avaliação for automática, mantenha os padrões null e {} quando não houver parecer suplementar. Estados pendente, reprovado e qualquer outro diferente de conforme bloqueiam. O texto justifica o estado. Leia e resolva eventuais contradições manualmente.
4. Execute python3 scripts/regressao.py revisao.json. A seleção é lida novamente e seus arquivos locais são reconferidos. O código 0 ainda requer aprovação editorial. Qualquer código diferente de zero impede entrega. A validação não autentica um registro histórico adulterado em conjunto com os respectivos hashes. Confira shaSelecao contra o registro independente do passo 1. URLs externas continuam sujeitas à inspeção humana.

## Migração

Preserve fichas e imagens antigas. Em cópias, confira a procedência, inclua o hash da ficha da matriz e preencha os pareceres estruturados após inspeção. Nunca converta automaticamente texto livre em conforme. Revalide a seleção e registre a nova revisão como retrospectiva. Não atualize hashes de arquivos substituídos para fazer uma revisão antiga passar.

## Confirmação dos pareceres

Execute `python3 scripts/regressao.py revisao.json` após preencher os pareceres. A execução substitui o HTML anterior por um aviso de bloqueio antes de ler a ficha. Erros mantêm a revisão bloqueada. Se a pasta estiver sem permissão de escrita, descarte o HTML antigo e corrija a permissão antes de usar o resultado.

Quando todos os demais controles passarem, o HTML ainda mostrará “Bloqueada” e exibirá um código. Inspecione a candidata, os recortes e cada parecer. Só depois da conferência manual execute `python3 scripts/regressao.py revisao.json --confirmar CODIGO` com o código exibido. Não automatize essa confirmação. O programa valida novamente os arquivos e grava `revisao.inspecao.json` ao lado da ficha. Preserve esse registro. Nas conferências seguintes basta executar o comando sem a opção.

O registro vincula candidata, original, seleção, regras e conteúdo integral da revisão, incluindo pareceres, coordenadas e referências. Até uma reformatação do JSON exige reconfirmação. Ao trocar a imagem, recomece os pareceres como pendentes e faça nova inspeção. O código identifica o conjunto conferido, sem autenticar o revisor nem substituir aprovação editorial. Uma revisão antiga sem registro precisa de conferência humana.

## Vistas e oclusões

Nas pranchas alinhadas, cada vista ocupa uma coluna de largura igual, na ordem declarada. O limite de cada coluna é arredondado ao pixel mais próximo. Recortes da candidata devem caber inteiros na coluna e usar valores inteiros em pixels. Os pontos da matriz e da candidata usam coordenadas absolutas nas respectivas imagens. Em uma matriz antiga, siga a ordem física original das colunas e use mapaMatriz para indicar a vista anatômica correspondente. As referências avulsas são verificadas contra a imagem inteira. Cenas e detalhes não são divididos em colunas.

Quando a máscara ocultar a boca de frente, registre apenas o que de fato não está visível. Exemplos independentes para a mesma vista seguem abaixo.

| Campo na revisão | Valor | Código da dispensa |
|---|---|---|
| casos.naturalidade.frente | `[null,"oculta","Máscara cobre a região perioral"]` | `oculta_regra/naturalidade/frente` |
| parecerFacial.frente.boca | `["oculta","Máscara cobre a boca"]` | `oculta_grupo/boca/frente` |
| marcosOcultos.frente.boca | `"Máscara cobre a boca"` e ponto ausente ou nulo | `oculta_marco/boca/frente` |

Cada código exige aprovação e evidência próprias conforme [Dispensas](dispensas.md). A dispensa de uma regra não se estende ao grupo ou ao marco. Mantenha no mínimo três marcos distintos comparáveis por vista da matriz. Sem evidência ou marcos suficientes, preserve a pendência. Revise manualmente a posição anatômica, a pose e a oclusão. A validação de coordenadas não detecta uma imagem duplicada dentro de outra coluna.

## Qualidade das evidências

Todo parecer facial informado participa da revisão, inclusive para grupos e vistas adicionais ou sem matriz. Uma falha ou pendência bloqueia a confirmação. A ausência de uma vista na matriz não invalida uma observação visual da candidata. Registre oclusões com as evidências específicas descritas acima.

Descreva o que observou e onde. Por exemplo, “A faixa cobre a orelha esquerda sem interrupção”. Pareceres conformes, descrições das referências, oclusões e justificativas de dispensa exigem pelo menos duas palavras diferentes, dez letras no total e quatro letras distintas. Esses limites formais não comprovam a veracidade nem o mérito do parecer.

Em cada coluna, o menor lado do recorte deve atingir 4% do menor lado da coluna, arredondado ao pixel mais próximo, com mínimo de 8 e máximo de 32 pixels para essa exigência. Nas referências avulsas, cenas e detalhes, calcule com as dimensões da imagem inteira. No Kakashi de 2172 × 724 em cinco vistas são 17 pixels por lado para a candidata. Inclua contexto suficiente para localizar o traço.

A comparação entre regras bloqueia recortes cuja área de interseção alcance 90% da união na mesma vista da candidata ou no mesmo arquivo de referência. Use recortes próprios para cada região. Se a evidência estiver oculta, registre a oclusão. Não desloque a caixa apenas para passar no teste. Os limites são experimentais e não determinam se o conteúdo corresponde à anatomia pretendida.

## Vínculo da fase e anatomia

Declare o caminho da matriz na seleção e na revisão, relativo a cada ficha. As duas declarações devem apontar para o mesmo arquivo. Se existir `matriz-facial.json` junto à ficha, omitir ou trocar essa matriz bloqueia a validação. Nenhuma matriz é herdada de pastas superiores ou das pastas de imagens. Em subpastas, indique explicitamente a matriz da fase. Confira a fase no índice do projeto, pois o script não descobre uma matriz que ficou fora da pasta e não foi declarada.

Em `grupos` inclua pelo menos `olhos`, `pálpebras`, `nariz`, `boca`, `contorno`, `assimetrias`, `implantação`, `orelhas` e `pescoço`. Confira formato e transição do queixo ao pescoço, implantação do cabelo e posição das orelhas. Preserve também grupos próprios do personagem. Ao migrar, copie a ficha anterior, mantenha a imagem e os marcos originais, acrescente os grupos faltantes, atualize o hash da nova ficha e deixe a avaliação pendente até a inspeção.

Nas pranchas de rosto, corpo e figurino completo, preencha os nove pareceres em cada uma das cinco vistas faciais, mesmo sem matriz. A vista de costas continua reservada à inspeção do figurino. Cenas e detalhes não exigem a grade de cinco vistas. Registre separadamente as oclusões de cada grupo, regra e marco conforme a seção acima. Incluir um grupo na ficha não comprova sua visibilidade nem substitui a inspeção.

## Cenas em pose livre com matriz

Declare `"escopo": "cena"` e, por exemplo, `"vistas": ["enquadramento"]` na seleção e na revisão. Use `"geometria": null` na seleção. Registre a dispensa `escopo_livre` com evidência vinculada ao plano. Se não houver referência fotográfica alinhada, siga também o procedimento de `sem_par`. Mantenha os vínculos da matriz, os atributos preservados, as fontes, os recortes por regra e os pareceres fotográficos aplicáveis.

Em `parecerFacial.enquadramento`, preencha todos os grupos da matriz, inclusive traços individuais. Repita por enquadramento declarado. Use `["conforme","observação específica"]` para traços conferidos e `["oculta","justificativa específica"]` para os encobertos. Cada oclusão requer aprovação documentada, por exemplo `oculta_grupo/boca/enquadramento`. A dispensa de um grupo não cobre uma regra de textura. Sem nenhum grupo anatômico visível e conferido, a identidade permanece pendente.

Não use mapaMatriz ou marcosOcultos para forçar correspondência com a pose de referência. Deixe pontos vazio. O relatório exibe a matriz integral e a cena para inspeção visual. O validador confere os vínculos e pareceres sem calcular desvios de pontos entre poses distintas. Ele não reconhece a pessoa automaticamente. Confira os traços na imagem original antes de confirmar.

Uma prancha alinhada continua exigindo os marcos correspondentes. Não altere o escopo na revisão para contornar uma divergência.
