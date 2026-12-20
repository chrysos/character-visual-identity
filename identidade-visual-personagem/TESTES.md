# Como executar os testes

A suíte usa Python 3, Pillow com suporte a LittleCMS e ImageMagick 7 com o comando `magick` no PATH. Ambiente de referência em macOS com Python 3.15, Pillow 12.3.0 e ImageMagick 7.1.2-21. Use um ambiente virtual separado para manter a pasta da skill limpa.

Em um terminal na raiz do pacote, com Python e ImageMagick já instalados, execute os comandos abaixo. A instalação do Pillow pode exigir rede. A execução dos testes é local.

```sh
python3 -m venv ../venv-identidade
. ../venv-identidade/bin/activate
python -m pip install -r requirements.txt
magick -version
python -I -B -m unittest discover -s tests -v
```

Para executar apenas o ensaio de ponta a ponta, use `python -I -B -m unittest discover -s tests -p test_fluxo.py -v`. Para rodar de outra pasta, substitua `tests` pelo caminho absoluto do diretório de testes. O resultado esperado é `OK` e código de saída zero.

## O que está sendo conferido

Os arquivos temporários são gerados em cada teste e descartados ao final. O ensaio cria uma prancha sintética de cinco colunas, duas fontes locais de figurino, amostras de textura, matriz, seleção, revisão e evidências simuladas de oclusão. Ele executa as ferramentas reais de pré-validação e revisão, inclusive a geração do relatório HTML. Não precisa de conta, modelo de IA, imagens de personagens ou diretórios de trabalho anteriores.

O controle positivo exige confirmação simulada, invalida o relatório ao alterar o vínculo da seleção e verifica a recuperação com os dados restaurados. O ensaio de retoques sucessivos verifica duas etapas, alterações externas, referências trocadas e vínculos ausentes ou adulterados. Outros 19 testes exercitam falhas individuais. Cada caso negativo verifica o motivo e a ausência de opção para confirmar ou de mensagem de aprovação pendente.

Os dados de teste simulam funções documentais, inclusive campos de foto real. A suíte não comprova a origem de fotos, a qualidade artística, a anatomia de uma pessoa real ou a decisão de um revisor. Nunca use o auxiliar de confirmação sintética em produção.
