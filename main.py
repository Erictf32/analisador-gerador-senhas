"""
main.py
-------
Menu principal que integra o analisador e o gerador de senhas.
Execute com: python main.py
"""

import analisador
import gerador


def cabecalho():
    print("\n" + "#" * 50)
    print("#" + " " * 48 + "#")
    print("#   FERRAMENTA DE ANÁLISE E GERAÇÃO DE SENHAS   #")
    print("#" + " " * 48 + "#")
    print("#" * 50)


def menu():
    print("\nEscolha uma opção:")
    print("  [1] Analisar a força de uma senha")
    print("  [2] Gerar uma senha segura")
    print("  [0] Sair")
    return input("\nOpção: ").strip()


def pergunta_sim_nao(pergunta, padrao=True):
    """Faz uma pergunta de sim/não. Enter usa o valor padrão."""
    sufixo = "[S/n]" if padrao else "[s/N]"
    resposta = input(f"{pergunta} {sufixo}: ").strip().lower()
    if resposta == "":
        return padrao
    return resposta in ("s", "sim", "y", "yes")


def fluxo_analisar(wordlist):
    """Fluxo de análise de senha."""
    senha = input("\nDigite a senha para analisar: ")
    if not senha:
        print("[erro] Nenhuma senha digitada.")
        return
    resultado = analisador.analisar_senha(senha, wordlist)
    analisador.imprimir_resultado(resultado)


def fluxo_gerar(wordlist):
    """Fluxo de geração de senha."""
    print("\n--- Configuração da senha ---")

    # Tamanho
    entrada_tam = input("Tamanho da senha (padrão 16): ").strip()
    try:
        tamanho = int(entrada_tam) if entrada_tam else 16
    except ValueError:
        print("[aviso] Valor inválido, usando 16.")
        tamanho = 16

    # Tipos de caractere
    usar_min = pergunta_sim_nao("Incluir letras minúsculas?", True)
    usar_mai = pergunta_sim_nao("Incluir letras maiúsculas?", True)
    usar_num = pergunta_sim_nao("Incluir números?", True)
    usar_sim = pergunta_sim_nao("Incluir símbolos?", True)

    try:
        senha, entropia = gerador.gerar_com_relatorio(
            tamanho=tamanho,
            usar_minusculas=usar_min,
            usar_maiusculas=usar_mai,
            usar_numeros=usar_num,
            usar_simbolos=usar_sim,
        )
    except ValueError as e:
        print(f"[erro] {e}")
        return

    print("\n" + "=" * 50)
    print(f"  Senha gerada:  {senha}")
    print(f"  Entropia:      {entropia:.1f} bits")
    print("=" * 50)

    # Bônus: analisa a própria senha gerada para provar que é forte
    if pergunta_sim_nao("\nQuer analisar esta senha gerada?", True):
        resultado = analisador.analisar_senha(senha, wordlist)
        analisador.imprimir_resultado(resultado)


def main():
    cabecalho()

    # Carrega a wordlist uma vez só, no início (pode demorar um pouco)
    print("\nCarregando lista de senhas vazadas...")
    wordlist = analisador.carregar_wordlist()
    if wordlist is None:
        print("[aviso] rockyou.txt não encontrada.")
        print("        A checagem de vazamento ficará desativada.")
    else:
        print(f"[ok] {len(wordlist):,} senhas vazadas carregadas.")

    while True:
        opcao = menu()
        if opcao == "1":
            fluxo_analisar(wordlist)
        elif opcao == "2":
            fluxo_gerar(wordlist)
        elif opcao == "0":
            print("\nAté mais! Mantenha suas senhas seguras. \n")
            break
        else:
            print("[erro] Opção inválida. Tente novamente.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nEncerrado pelo usuário. Até mais!\n")
