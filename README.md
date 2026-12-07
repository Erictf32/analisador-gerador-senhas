# Analisador e Gerador de Senhas Seguras

Projeto desenvolvido para a atividade de Extensão Hackerspace da Universidade Federal de São Carlos (UFSCar) - Campus Sorocaba, organizada pelo [HackoonSpace](https://hackoonspace.com/).

## Conceito do projeto

Este projeto é uma ferramenta em Python que ajuda o usuário a entender e melhorar a segurança das suas senhas. Ela tem dois modos: um **analisador**, que avalia a força de uma senha, e um **gerador**, que cria senhas fortes e aleatórias de acordo com os critérios escolhidos pelo usuário. A ferramenta pode ser usada pelo terminal ou por uma interface gráfica.

O objetivo educativo é mostrar na prática por que certas senhas são frágeis. Para isso, o analisador combina três sinais:

1. **Entropia**: a resistência teórica da senha a um ataque de força bruta, calculada por `comprimento × log₂(tamanho do alfabeto)` e convertida em uma estimativa de tempo para quebrar a senha.
2. **Vazamentos**: verifica se a senha aparece na `rockyou.txt`, uma lista com milhões de senhas reais expostas no vazamento da empresa RockYou em 2009.
3. **Padrões previsíveis**: detecta palavras comuns (inclusive disfarçadas com *leet speak*, como `P@ssw0rd`), sequências de teclado (`qwerty`, `1234`, `!@#$%`), sequências crescentes ou decrescentes (`abc`, `987`) e anos (`1990`, `2024`).

A partir dos padrões encontrados, o programa calcula uma **entropia efetiva**, que desconta a previsibilidade da senha. Assim, uma senha como `Senha123!`, que pela entropia teórica pareceria forte (59 bits), é classificada corretamente como **média** (45 bits efetivos), porque um atacante real testaria esses padrões antes de partir para a força bruta.

## Pré-requisitos e recursos utilizados

O projeto foi desenvolvido em **Python 3** e usa apenas módulos da biblioteca padrão. Não é necessário instalar nenhum pacote externo. Os destaques são:

1. `secrets`: geração de senhas com aleatoriedade criptográfica (em vez do módulo `random`, que é previsível)
2. `tkinter`: interface gráfica (já vem com o Python na maioria dos sistemas)

Recursos externos:

1. **rockyou.txt**: lista de senhas vazadas, disponível em [naive-hashcat](https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt) ou já incluída no Kali Linux em `/usr/share/wordlists/rockyou.txt`. Como o arquivo completo tem cerca de 130 MB, ele não está neste repositório; incluímos a `rockyou_exemplo.txt`, com cerca de 100 senhas comuns, para testes.
2. O conceito de senhas por frases aleatórias foi inspirado no quadrinho [Password Strength, da xkcd](https://xkcd.com/936/).

## Passo a passo

1. Estudamos os critérios que tornam uma senha forte ou fraca e o conceito de entropia.
2. Implementamos o cálculo de entropia, a estimativa de tempo para quebrar a senha e a checagem na `rockyou.txt` (`analisador.py`).
3. Implementamos o gerador de senhas usando o módulo `secrets`, garantindo que a senha gerada contenha todos os tipos de caractere escolhidos (`gerador.py`).
4. Juntamos os dois módulos em um menu de terminal (`main.py`).
5. Implementamos a detecção de padrões previsíveis e o cálculo da entropia efetiva, integrando-os à nota final da senha (`padroes.py`).
6. Criamos uma interface gráfica com duas abas (Analisar e Gerar), com análise em tempo real e barra de força colorida (`gui.py`).
7. Testamos a ferramenta com várias senhas e ajustamos a calibração das penalidades para reduzir falsos positivos.

### Estrutura dos arquivos

| Arquivo | Função |
|---------|--------|
| `analisador.py` | Avalia a senha: composição, entropia, tempo para quebrar, vazamento e nota final |
| `gerador.py` | Gera senhas aleatórias seguras com o módulo `secrets` |
| `padroes.py` | Detecta padrões previsíveis e calcula a penalidade |
| `main.py` | Menu de terminal que junta o analisador e o gerador |
| `gui.py` | Interface gráfica que usa os mesmos módulos |
| `rockyou_exemplo.txt` | Pequena lista de senhas vazadas para testes |

## Instalação

1. Tenha o Python 3 instalado.
2. Clone o repositório:
   ```
   git clone https://github.com/SEU-USUARIO/analisador-gerador-senhas.git
   cd analisador-gerador-senhas
   ```
3. (Opcional) Para ativar a checagem de vazamentos, coloque um arquivo chamado `rockyou.txt` na pasta do projeto. Pode ser a lista completa ou a de exemplo:
   ```
   cp rockyou_exemplo.txt rockyou.txt
   ```
4. (Somente Linux) Se a interface gráfica acusar falta do tkinter:
   ```
   sudo apt install python3-tk
   ```

## Execução

Modo terminal:
```
python main.py
```

Modo gráfico:
```
python gui.py
```

Também é possível testar cada módulo separadamente:
```
python analisador.py
python gerador.py
python padroes.py
```

Dependendo do sistema, pode ser necessário usar `python3` no lugar de `python`.

## Bugs/problemas conhecidos

- **A estimativa de tempo é didática.** Ela assume um atacante fazendo 10 bilhões de tentativas por segundo, em um ataque offline. Na prática, a velocidade depende muito do algoritmo de hash usado para guardar a senha (MD5 é muito mais rápido de atacar do que bcrypt ou Argon2).
- **A lista de palavras comuns é curta.** Ela serve para fins didáticos; ferramentas profissionais, como a biblioteca [zxcvbn](https://github.com/dropbox/zxcvbn), usam dicionários com milhares de palavras.
- **Falsos positivos na detecção de padrões.** Palavras comuns podem ser encontradas dentro de senhas longas e aleatórias, e cerca de 1% das senhas geradas pelo próprio programa recebem uma pequena penalidade porque um trecho como `!@#` aparece por acaso. Para reduzir o impacto, a penalidade de palavras é proporcional ao tamanho da palavra em relação à senha.
- **Detecção de repetições foi removida.** Tentamos detectar caracteres repetidos (como `111`), mas contagens numéricas como `...9101112...` geram repetições acidentais ao juntar os números, o que causava muitos falsos positivos. Optamos por remover essa verificação.
- **Senhas de contagens longas** (como `12345678910111213`) podem ser classificadas como fortes por causa do tamanho, mesmo sendo previsíveis. A sequência inicial é detectada, mas a continuação da contagem não.
- **Carregamento da rockyou.txt completa** pode levar alguns segundos e usar bastante memória, porque a lista inteira é carregada de uma vez.
- **Aparência da interface gráfica** pode variar entre Windows, macOS e Linux, porque o tkinter usa os componentes visuais de cada sistema.

## Autores

* Nome do integrante 1 ([usuario-github](https://github.com/usuario-github))
* Nome do integrante 2
* Nome do integrante 3

## Demais anotações e referências

- [Have I Been Pwned - Pwned Passwords](https://haveibeenpwned.com/Passwords): base pública de senhas vazadas, uma possível evolução do projeto.
- [zxcvbn](https://github.com/dropbox/zxcvbn): biblioteca de estimativa de força de senhas usada na indústria.
- [Documentação do módulo secrets](https://docs.python.org/3/library/secrets.html)
- [NIST SP 800-63B](https://pages.nist.gov/800-63-3/sp800-63b.html): recomendações do NIST sobre senhas e autenticação.

## Imagens/screenshots

Análise de uma senha que está na lista de vazamentos:

![Senha vazada](imagens/01-senha-vazada.png)

Análise de uma senha com padrões previsíveis, mostrando a diferença entre a entropia teórica e a real:

![Padrões previsíveis](imagens/02-padroes-previsiveis.png)

Geração de uma senha segura e sua análise:

![Gerador de senhas](imagens/03-gerador.png)
