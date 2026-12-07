"""
analisador.py
-------------
Avalia a força de uma senha com base em critérios objetivos:
- tamanho
- variedade de caracteres (minúsculas, maiúsculas, números, símbolos)
- entropia (bits de aleatoriedade)
- presença em lista de senhas vazadas (rockyou.txt)
"""

import math
import os
import string

import padroes


def analisar_composicao(senha):
    """Verifica quais tipos de caractere a senha contém."""
    composicao = {
        "minusculas": any(c in string.ascii_lowercase for c in senha),
        "maiusculas": any(c in string.ascii_uppercase for c in senha),
        "numeros": any(c in string.digits for c in senha),
        "simbolos": any(c in string.punctuation for c in senha),
    }
    return composicao


def calcular_entropia(senha):
    """
    Calcula a entropia da senha em bits.
    Fórmula: comprimento * log2(tamanho_do_alfabeto)

    O 'tamanho do alfabeto' é a soma dos conjuntos de caracteres usados.
    Quanto maior a entropia, mais difícil quebrar a senha por força bruta.
    """
    composicao = analisar_composicao(senha)

    tamanho_alfabeto = 0
    if composicao["minusculas"]:
        tamanho_alfabeto += 26
    if composicao["maiusculas"]:
        tamanho_alfabeto += 26
    if composicao["numeros"]:
        tamanho_alfabeto += 10
    if composicao["simbolos"]:
        tamanho_alfabeto += len(string.punctuation)  # 32 símbolos

    if tamanho_alfabeto == 0:
        return 0.0

    entropia = len(senha) * math.log2(tamanho_alfabeto)
    return entropia


def tempo_para_quebrar(entropia):
    """
    Estima (de forma didática) o tempo para quebrar a senha por força bruta,
    assumindo 10 bilhões de tentativas por segundo (um atacante moderno).
    Retorna uma string legível.
    """
    if entropia == 0:
        return "instantâneo"

    combinacoes = 2 ** entropia
    tentativas_por_segundo = 10_000_000_000  # 10^10
    segundos = combinacoes / (2 * tentativas_por_segundo)  # em média, metade

    if segundos < 1:
        return "menos de 1 segundo"
    if segundos < 60:
        return f"{segundos:.0f} segundos"
    if segundos < 3600:
        return f"{segundos / 60:.0f} minutos"
    if segundos < 86400:
        return f"{segundos / 3600:.0f} horas"
    if segundos < 31_536_000:
        return f"{segundos / 86400:.0f} dias"

    anos = segundos / 31_536_000
    if anos < 1_000_000:
        return f"{anos:,.0f} anos"
    if anos < 1_000_000_000:
        return f"{anos / 1_000_000:,.0f} milhões de anos"
    return f"{anos / 1_000_000_000:,.0f} bilhões de anos"


def carregar_wordlist(caminho="rockyou.txt"):
    """
    Carrega a lista de senhas vazadas em um conjunto (set) para busca rápida.
    Se o arquivo não existir, retorna None e o programa segue sem essa checagem.
    """
    if not os.path.exists(caminho):
        return None

    senhas_vazadas = set()
    # errors="ignore" porque a rockyou tem alguns bytes inválidos
    with open(caminho, "r", encoding="latin-1", errors="ignore") as arquivo:
        for linha in arquivo:
            senhas_vazadas.add(linha.strip())
    return senhas_vazadas


def foi_vazada(senha, wordlist):
    """Verifica se a senha está na lista de senhas vazadas."""
    if wordlist is None:
        return None  # não foi possível checar
    return senha in wordlist


def entropia_efetiva(entropia, penalidade):
    """
    Calcula a entropia "efetiva" descontando os padrões previsíveis.

    A entropia teórica assume que a senha é aleatória. Se ela tem padrões
    (penalidade > 0), um atacante esperto os testa primeiro, então a
    resistência REAL é menor. Reduzimos a entropia proporcionalmente à
    penalidade: penalidade 100 corta a entropia pela metade.

    Isso conecta os dois sinais num único número comparável.
    """
    fator_reducao = 1 - (penalidade / 200.0)  # penalidade 100 -> fator 0.5
    return entropia * fator_reducao


# Códigos de cor ANSI, nomeados para facilitar a leitura
_VERMELHO = "\033[91m"
_AMARELO = "\033[93m"
_VERDE = "\033[92m"


def classificar(entropia, vazada, penalidade=0):
    """
    Dá uma nota final para a senha combinando entropia, vazamento e
    padrões previsíveis. Retorna (nota, cor_ansi) para exibição.
    """
    if vazada:
        return "MUITO FRACA (já foi vazada!)", _VERMELHO

    # Usa a entropia efetiva (já descontados os padrões) para classificar
    efetiva = entropia_efetiva(entropia, penalidade)

    if efetiva < 28:
        nota, cor = "FRACA", _VERMELHO
    elif efetiva < 36:
        nota, cor = "MÉDIA", _AMARELO
    elif efetiva < 60:
        nota, cor = "FORTE", _VERDE
    else:
        nota, cor = "MUITO FORTE", _VERDE

    # Teto de segurança: padrões graves (penalidade alta) impedem que a
    # senha seja classificada como forte, mesmo com entropia alta.
    # Uma senha com padrões conhecidos nunca deveria parecer "forte".
    if penalidade >= 45 and nota in ("FORTE", "MUITO FORTE"):
        nota, cor = "MÉDIA", _AMARELO
    elif penalidade >= 25 and nota == "MUITO FORTE":
        nota, cor = "FORTE", _VERDE

    return nota, cor


def gerar_sugestoes(senha, composicao, entropia, vazada, lista_padroes=None):
    """Monta uma lista de sugestões de melhoria para a senha."""
    sugestoes = []

    if vazada:
        sugestoes.append("Esta senha está em listas públicas de vazamentos. Troque imediatamente.")

    # Alerta sobre cada padrão previsível encontrado
    if lista_padroes:
        for p in lista_padroes:
            sugestoes.append(f"Evite padrões previsíveis: {p.lower()}")
    if len(senha) < 12:
        sugestoes.append("Use pelo menos 12 caracteres (quanto mais, melhor).")
    if not composicao["maiusculas"]:
        sugestoes.append("Adicione letras maiúsculas.")
    if not composicao["minusculas"]:
        sugestoes.append("Adicione letras minúsculas.")
    if not composicao["numeros"]:
        sugestoes.append("Adicione números.")
    if not composicao["simbolos"]:
        sugestoes.append("Adicione símbolos (ex: ! @ # $ %).")
    if entropia < 60 and not sugestoes:
        sugestoes.append("Aumente o comprimento para elevar a entropia.")

    if not sugestoes:
        sugestoes.append("Ótima senha! Nenhuma melhoria necessária.")

    return sugestoes


def analisar_senha(senha, wordlist=None):
    """
    Função principal do analisador. Retorna um dicionário com todos os
    resultados da análise. Serve tanto para uso interno quanto pelo gerador.
    """
    composicao = analisar_composicao(senha)
    entropia = calcular_entropia(senha)
    vazada = foi_vazada(senha, wordlist)

    # Detecta padrões previsíveis e obtém a penalidade
    resultado_padroes = padroes.detectar_padroes(senha)
    penalidade = resultado_padroes["penalidade"]
    lista_padroes = resultado_padroes["padroes"]

    # A classificação e o tempo agora usam a entropia EFETIVA
    efetiva = entropia_efetiva(entropia, penalidade)
    nota, cor = classificar(entropia, vazada, penalidade)
    sugestoes = gerar_sugestoes(senha, composicao, entropia, vazada, lista_padroes)

    return {
        "senha": senha,
        "tamanho": len(senha),
        "composicao": composicao,
        "entropia": entropia,
        "entropia_efetiva": efetiva,
        "penalidade_padroes": penalidade,
        "padroes_encontrados": lista_padroes,
        "tempo_quebra": tempo_para_quebrar(efetiva),
        "vazada": vazada,
        "nota": nota,
        "cor": cor,
        "sugestoes": sugestoes,
    }


def imprimir_resultado(resultado):
    """Imprime o resultado da análise de forma formatada no terminal."""
    reset = "\033[0m"
    cor = resultado["cor"]

    print("\n" + "=" * 50)
    print(f"  Senha analisada: {resultado['senha']}")
    print("=" * 50)
    print(f"  Tamanho:        {resultado['tamanho']} caracteres")

    comp = resultado["composicao"]
    tipos = []
    if comp["minusculas"]:
        tipos.append("minúsculas")
    if comp["maiusculas"]:
        tipos.append("maiúsculas")
    if comp["numeros"]:
        tipos.append("números")
    if comp["simbolos"]:
        tipos.append("símbolos")
    print(f"  Composição:     {', '.join(tipos) if tipos else 'nenhuma'}")

    print(f"  Entropia:       {resultado['entropia']:.1f} bits")

    # Mostra a entropia efetiva só quando ela difere da teórica
    # (ou seja, quando houve penalidade por padrões)
    if resultado["penalidade_padroes"] > 0:
        print(f"  Entropia real:  {resultado['entropia_efetiva']:.1f} bits "
              f"(reduzida por padrões previsíveis)")

    print(f"  Tempo p/ quebrar: {resultado['tempo_quebra']}")

    if resultado["vazada"] is None:
        print("  Vazamento:      não verificado (rockyou.txt ausente)")
    elif resultado["vazada"]:
        print("  Vazamento:      SIM — senha encontrada em vazamentos!")
    else:
        print("  Vazamento:      não encontrada em vazamentos")

    print(f"  Nota:           {cor}{resultado['nota']}{reset}")

    print("\n  Sugestões:")
    for s in resultado["sugestoes"]:
        print(f"   - {s}")
    print("=" * 50 + "\n")


# Permite testar o módulo isoladamente: python analisador.py
if __name__ == "__main__":
    wl = carregar_wordlist()
    if wl is None:
        print("[aviso] rockyou.txt não encontrada — checagem de vazamento desativada.")
    senha_teste = input("Digite uma senha para analisar: ")
    resultado = analisar_senha(senha_teste, wl)
    imprimir_resultado(resultado)
