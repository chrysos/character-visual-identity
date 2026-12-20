# Identidade visual de personagem

Skill para Codex que ajuda a manter a aparência de uma pessoa ou personagem entre imagens. Organiza referências por fase da vida, registra decisões aprovadas e compara cada nova imagem com a matriz visual escolhida.

**Prévia experimental em português.** A geração depende de uma ferramenta de imagem disponível no seu ambiente. Os scripts locais ajudam a revisar as imagens e não fazem reconhecimento facial.

## Estudos de identidade visual

### 01 · Barack Obama em dezembro de 2012

**Como preservar o rosto quando a expressão muda?** O sorriso altera a abertura da boca e o volume aparente das bochechas. Neste estudo, cada fotografia ajudou a responder a uma pergunta diferente.

> Reconstrua a aparência de Barack Obama em dezembro de 2012. Mostre o rosto de frente, em três quartos e de perfil, com expressão neutra. Mantenha a câmera e a iluminação fixas. Preserve as assimetrias naturais ao girar a cabeça.

![Estudo sintético de Barack Obama em três ângulos, inspirado em dezembro de 2012](exemplos/obama-2012.png)

*Imagem gerada por IA. Esta prancha de três vistas é anterior ao protocolo atual de cinco ângulos.*

| Referência fotográfica | O que observar |
| --- | --- |
| [Retrato frontal](https://commons.wikimedia.org/wiki/File:President_Barack_Obama.jpg) | Largura do rosto, implantação do cabelo e posição das orelhas. |
| [Registro no Salão Oval](https://commons.wikimedia.org/wiki/File:Barack_Obama_in_the_Oval_Office.jpg) | Abertura das pálpebras e formato dos lábios em repouso. A mão encobre parte da mandíbula. |
| [Vista lateral](https://commons.wikimedia.org/wiki/File:Barack_Obama_profile.jpg) | Contorno do nariz e do queixo. A inclinação da cabeça limita a precisão do perfil reconstruído. |

**Decisão de reconstrução.** Marcamos 66 pontos em cada uma das duas primeiras fotos. Ao trocar a escala de comparação da distância entre olhos e boca pela distância entre as pupilas, a mesma face passou de aparentemente mais estreita a mais larga. Por isso, mantivemos a silhueta do retrato frontal e usamos a segunda foto para orientar a expressão em repouso.

## Instalação

Com Git, Python 3 e ImageMagick 7 disponíveis, execute em um terminal compatível com Bash. O comando de instalação só copia a skill se o destino ainda não existir.

```sh
git clone https://github.com/chrysos/identidade-visual-personagem.git
cd identidade-visual-personagem
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r identidade-visual-personagem/requirements.txt
magick -version
(cd identidade-visual-personagem && python -I -B -m unittest discover -s tests -v)
```

Depois que os testes passarem, instale a pasta da skill.

```sh
destino="${CODEX_HOME:-$HOME/.codex}/skills/identidade-visual-personagem"
mkdir -p "$(dirname "$destino")"
mkdir "$destino" && cp -R identidade-visual-personagem/. "$destino/"
```

Abra uma nova sessão do Codex com o ambiente virtual ativo. Peça `$identidade-visual-personagem` e informe o personagem, a fase e o uso pretendido. Para atualizar uma instalação existente, compare as versões e preserve suas alterações locais.

## Como funciona

1. **Pesquisa.** Separe registros documentados, inferências e escolhas artísticas. Confira roupa e acessórios em mais de uma referência independente.
2. **Matriz.** Registre a fase, a anatomia, a pigmentação e a iluminação aprovadas. A ficha atual usa frente, dois ângulos de três quartos e dois perfis. Figurinos completos incluem costas.
3. **Geração.** Prepare a seleção de referências e confira os anexos antes de gerar. Guarde cada tentativa separadamente.
4. **Revisão.** Compare recortes, marcos e iluminação. Em retoques, confirme que nenhum pixel externo ao alvo mudou. Um parecer humano ainda é necessário.

### Conferência local

A partir da raiz do repositório, use os modelos de [seleção](identidade-visual-personagem/references/selecao-modelo.json) e [revisão](identidade-visual-personagem/references/revisao-modelo.json) numa pasta de projeto separada. Substitua os exemplos pelos dados do seu projeto, inclusive arquivos, coordenadas e hashes.

```sh
python identidade-visual-personagem/scripts/prevenir.py projeto/selecao.json
# Após gerar e preencher a revisão
python identidade-visual-personagem/scripts/regressao.py projeto/revisao.json
```

Abra o relatório HTML ao lado da revisão. Só confirme depois de conferir os recortes e pareceres. O código de confirmação identifica a versão inspecionada. Uma alteração exige nova conferência.

## Limites e privacidade

- A verificação depende dos marcos e das classificações informados. Poses livres exigem análise visual. Para uma cena coletiva, revise cada identidade separadamente.
- A detecção de cópias pode falhar com compressão ou transformações combinadas. Semelhança visual exige julgamento humano.
- Use apenas arquivos locais confiáveis e autorizados. Relatórios podem incorporar retratos e referências. Mantenha-os fora do repositório público.

[Guia da skill](identidade-visual-personagem/SKILL.md) · [Mapa facial](identidade-visual-personagem/scripts/mapa/guia.md) · [Testes](identidade-visual-personagem/TESTES.md) · [Integridade](identidade-visual-personagem/references/integridade.md)

## Licença

A [licença MIT](LICENSE) cobre código, instruções e documentação textual. A imagem em `exemplos/` está excluída dessa licença.
