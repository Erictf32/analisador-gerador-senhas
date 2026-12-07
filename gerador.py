"""
gerador.py
----------
Gera senhas fortes e aleatórias.

IMPORTANTE: usamos o módulo 'secrets' em vez de 'random'.
O 'random' é previsível (bom para jogos, ruim para segurança).
O 'secrets' usa a fonte de aleatoriedade criptográfica do sistema
operacional, própria para senhas, tokens e chaves.
"""

import secrets
import string

# Precisa do analisador para garantir que a senha gerada é realmente forte
from analisador import calcular_entropia, analisar_composicao


def montar_alfabeto(usar_minusculas=True, usar_maiusculas=True,
                    usar_numeros=True, usar_simbolos=True):
    """Monta o conjunto de caracteres disponíveis conforme as opções."""
    alfabeto = ""
    if usar_minusculas:
        alfabeto += string.ascii_lowercase
    if usar_maiusculas:
        alfabeto += string.ascii_uppercase
    if usar_numeros:
        alfabeto += string.digits
    if usar_simbolos:
        alfabeto += string.punctuation
    return alfabeto


def garantir_variedade(senha, usar_minusculas, usar_maiusculas,
                       usar_numeros, usar_simbolos):
    """
    Verifica se a senha gerada realmente contém ao menos um caractere
    de cada tipo solicitado. Isso evita que, por azar, uma senha saia
    só com letras, por exemplo.
    """
    comp = analisar_composicao(senha)
    if usar_minusculas and not comp["minusculas"]:
        return False
    if usar_maiusculas and not comp["maiusculas"]:
        return False
    if usar_numeros and not comp["numeros"]:
        return False
    if usar_simbolos and not comp["simbolos"]:
        return False
    return True


def gerar_senha(tamanho=16, usar_minusculas=True, usar_maiusculas=True,
                usar_numeros=True, usar_simbolos=True):
    """
    Gera uma senha aleatória segura.

    Fica gerando até que a senha atenda a todos os tipos de caractere
    pedidos (garante variedade). Retorna a senha como string.
    """
    alfabeto = montar_alfabeto(usar_minusculas, usar_maiusculas,
                               usar_numeros, usar_simbolos)

    if not alfabeto:
        raise ValueError("Nenhum tipo de caractere foi selecionado.")

    if tamanho < 4:
        raise ValueError("O tamanho mínimo recomendado é 4 caracteres.")

    # Tenta até garantir variedade (raramente precisa de mais de 1 tentativa)
    while True:
        senha = "".join(secrets.choice(alfabeto) for _ in range(tamanho))
        if garantir_variedade(senha, usar_minusculas, usar_maiusculas,
                              usar_numeros, usar_simbolos):
            return senha


def gerar_com_relatorio(tamanho=16, **opcoes):
    """
    Gera uma senha e já retorna sua entropia junto, para exibição.
    """
    senha = gerar_senha(tamanho, **opcoes)
    entropia = calcular_entropia(senha)
    return senha, entropia


# Permite testar o módulo isoladamente: python gerador.py
if __name__ == "__main__":
    senha, entropia = gerar_com_relatorio(tamanho=16)
    print(f"Senha gerada: {senha}")
    print(f"Entropia:     {entropia:.1f} bits")
