"""
padroes.py
----------
Detecta padrões previsíveis em senhas — o tipo de coisa que um atacante
testa ANTES de partir para força bruta cega.

A motivação: a entropia teórica trata todos os caracteres como aleatórios.
Mas 'Senha123!' tem entropia "alta" e ainda assim é péssima, porque segue
padrões humanos previsíveis. Este módulo procura esses padrões e serve como
um segundo sinal (junto com a entropia e a checagem na rockyou) para dar
uma avaliação realista.
"""

import re
import string


# ----------------------------------------------------------------------
# Bases de dados dos padrões
# ----------------------------------------------------------------------

# Sequências de teclado comuns (linhas do teclado QWERTY)
SEQUENCIAS_TECLADO = [
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "1234567890",
    # Fileira numérica com Shift pressionado. Incluímos as duas variantes
    # comuns: a do 6 é '^' no layout US e '¨' no ABNT2 (teclado brasileiro).
    # Isso pega quem usa símbolos "em ordem de teclado" como !@#$% .
    "!@#$%^&*()",
    "!@#$%¨&*()",
]

# Palavras muito comuns em senhas (em PT e EN). Lista curta e didática;
# poderia ser expandida com um arquivo externo.
PALAVRAS_COMUNS = [
    "senha", "password", "admin", "root", "user", "usuario", "login",
    "welcome", "bemvindo", "master", "teste", "test", "qwerty", "abc",
    "love", "amor", "deus", "god", "money", "dinheiro", "sol", "casa",
    "brasil", "flamengo", "corinthians", "familia", "amigo", "hello",
    "iloveyou", "princess", "dragon", "monkey", "shadow", "michael",
    "superman", "batman", "pokemon", "master", "ninja",
]

# Mapa de substituições "leet speak" -> letra original.
# Usado para "desmascarar" senhas como P@ssw0rd -> password.
LEET = {
    "@": "a", "4": "a",
    "3": "e",
    "1": "i", "!": "i",
    "0": "o",
    "5": "s", "$": "s",
    "7": "t",
    "8": "b",
}


# ----------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------

def _normalizar_leet(texto):
    """
    Converte substituições leet speak de volta para letras.
    Ex: 'P@ssw0rd' -> 'password'. Isso revela palavras comuns
    disfarçadas com números e símbolos.
    """
    resultado = []
    for caractere in texto.lower():
        resultado.append(LEET.get(caractere, caractere))
    return "".join(resultado)


def _tem_sequencia(texto, tamanho_minimo=3):
    """
    Detecta sequências crescentes ou decrescentes de letras ou números.
    Ex: 'abc', 'cba', '123', '987'. Considera padrão a partir de 3 chars.

    Captura o bloco INTEIRO da sequência (ex: '1234', não '123'+'234'),
    estendendo enquanto o padrão de +1/-1 se mantiver.
    """
    texto = texto.lower()
    encontradas = []
    i = 0
    n = len(texto)

    while i < n - 1:
        # Descobre a direção da sequência que começa em i (+1, -1 ou nenhuma)
        diferenca = ord(texto[i + 1]) - ord(texto[i])

        # Só nos interessam passos de +1 (crescente) ou -1 (decrescente)
        # e apenas dentro do mesmo tipo (letra com letra, dígito com dígito)
        if diferenca in (1, -1) and texto[i].isalnum() and texto[i + 1].isalnum() \
           and texto[i].isalpha() == texto[i + 1].isalpha():
            # Estende o bloco enquanto o mesmo passo continuar
            fim = i + 1
            while fim < n - 1:
                proxima = ord(texto[fim + 1]) - ord(texto[fim])
                mesmo_tipo = texto[fim].isalpha() == texto[fim + 1].isalpha()
                if proxima == diferenca and mesmo_tipo:
                    fim += 1
                else:
                    break

            bloco = texto[i:fim + 1]
            if len(bloco) >= tamanho_minimo:
                encontradas.append((bloco, i, fim + 1))
            i = fim + 1  # pula para depois do bloco já capturado
        else:
            i += 1

    return encontradas


def _tem_sequencia_teclado(texto, tamanho_minimo=3):
    """
    Detecta trechos que aparecem em sequências de teclado.
    Ex: 'qwe', 'asd', 'zxc'. Verifica também na ordem inversa.

    Captura o maior bloco contínuo (ex: 'qwerty', não 'qwe'+'wer'+...),
    estendendo enquanto o trecho ainda existir em alguma linha do teclado.
    """
    texto = texto.lower()
    encontradas = []
    i = 0
    n = len(texto)

    while i <= n - tamanho_minimo:
        # Tenta achar o maior bloco possível começando em i.
        # Começa do trecho mínimo e vai aumentando enquanto for válido.
        melhor_fim = -1
        for fim in range(i + tamanho_minimo, n + 1):
            trecho = texto[i:fim]
            achou = any(trecho in linha or trecho in linha[::-1]
                        for linha in SEQUENCIAS_TECLADO)
            if achou:
                melhor_fim = fim  # esse tamanho ainda é válido, tenta maior
            else:
                break  # parou de ser válido; o melhor foi o anterior

        if melhor_fim != -1:
            encontradas.append((texto[i:melhor_fim], i, melhor_fim))
            i = melhor_fim  # pula para depois do bloco capturado
        else:
            i += 1

    return encontradas


def _tem_ano(texto):
    """
    Detecta anos plausíveis (1900-2099) embutidos na senha.
    Muito comuns porque as pessoas usam datas de nascimento/formatura.
    """
    anos = re.findall(r"(19\d{2}|20\d{2})", texto)
    return anos


def _tem_palavra_comum(texto):
    """
    Detecta palavras comuns na senha, inclusive disfarçadas com leet speak.
    Ex: 'password', 'senha', e também 'P@ssw0rd' (após normalizar).
    """
    encontradas = []
    texto_normalizado = _normalizar_leet(texto)

    for palavra in PALAVRAS_COMUNS:
        if palavra in texto_normalizado:
            encontradas.append(palavra)

    return encontradas


# ----------------------------------------------------------------------
# Função principal
# ----------------------------------------------------------------------

def detectar_padroes(senha):
    """
    Roda todas as verificações e retorna um dicionário com os padrões
    encontrados e uma penalidade sugerida.

    A penalidade é um número de 0 a 100 que representa o quanto a nota
    da senha deve ser rebaixada. Cada tipo de padrão contribui com um peso.
    """
    if not senha:
        return {"padroes": [], "penalidade": 0, "detalhes": {}}

    # Cada função retorna tuplas (trecho, inicio, fim)
    seq_raw = _tem_sequencia(senha)
    tec_raw = _tem_sequencia_teclado(senha)

    # Extrai só os textos das sequências
    teclado = [t for t, _, _ in tec_raw]
    sequencias = [t for t, _, _ in seq_raw]

    # Evita dupla contagem: se um trecho já foi pego como sequência de
    # teclado, não conta de novo como sequência genérica.
    teclado_set = set(teclado)
    sequencias = [s for s in sequencias if s not in teclado_set]

    detalhes = {
        "sequencias": sequencias,
        "teclado": teclado,
        "anos": _tem_ano(senha),
        "palavras": _tem_palavra_comum(senha),
    }

    # Monta lista de descrições legíveis dos padrões encontrados
    padroes = []
    penalidade = 0

    if detalhes["palavras"]:
        lista = ", ".join(set(detalhes["palavras"]))
        padroes.append(f"Contém palavra(s) comum(ns): {lista}")

        # Penalidade proporcional: quanto mais da senha é "coberto" pela
        # palavra comum, pior. 'senha' sozinha (100% da senha) pesa muito;
        # 'senha' dentro de uma senha longa e aleatória pesa pouco.
        maior_palavra = max(len(p) for p in detalhes["palavras"])
        cobertura = maior_palavra / len(senha)  # fração da senha
        # Escala de 0 a 40 conforme a cobertura, com mínimo de 10 se detectou
        penalidade += max(10, int(40 * cobertura))

    if detalhes["teclado"]:
        lista = ", ".join(set(detalhes["teclado"]))
        padroes.append(f"Contém sequência(s) de teclado: {lista}")
        penalidade += 25

    if detalhes["sequencias"]:
        lista = ", ".join(set(detalhes["sequencias"]))
        padroes.append(f"Contém sequência(s) previsível(is): {lista}")
        penalidade += 20

    if detalhes["anos"]:
        lista = ", ".join(set(detalhes["anos"]))
        padroes.append(f"Contém ano(s): {lista}")
        penalidade += 15

    # A penalidade é limitada a 100 (não faz sentido passar disso)
    penalidade = min(penalidade, 100)

    return {
        "padroes": padroes,
        "penalidade": penalidade,
        "detalhes": detalhes,
    }


# Permite testar o módulo isoladamente: python padroes.py
if __name__ == "__main__":
    testes = [
        "Senha123!",
        "P@ssw0rd",
        "qwerty2024",
        "Tr0ub4dor&xK9mp",
        "correto-cavalo-bateria",
        "abc123",
    ]
    for t in testes:
        resultado = detectar_padroes(t)
        print(f"\nSenha: {t}")
        print(f"  Penalidade: {resultado['penalidade']}")
        if resultado["padroes"]:
            for p in resultado["padroes"]:
                print(f"  - {p}")
        else:
            print("  - Nenhum padrão previsível detectado")
