"""
gui.py
------
Interface gráfica (GUI) simples em tkinter para a ferramenta de
análise e geração de senhas.

Reaproveita toda a lógica que já está em analisador.py e gerador.py.
A GUI é apenas a "casca visual" — não recalcula nada por conta própria.

Execute com: python gui.py
(o tkinter já vem junto com o Python padrão)
"""

import tkinter as tk
from tkinter import ttk, messagebox

import analisador
import gerador


# Cores para a barra de força, indexadas pela nota do analisador
CORES_NOTA = {
    "MUITO FRACA": "#c0392b",   # vermelho escuro
    "FRACA": "#e74c3c",         # vermelho
    "MÉDIA": "#f39c12",         # laranja
    "FORTE": "#27ae60",         # verde
    "MUITO FORTE": "#16a085",   # verde-azulado
}


def cor_da_nota(nota):
    """
    Descobre a cor certa a partir do texto da nota.
    A nota pode vir como 'MUITO FRACA (já foi vazada!)', então
    procuramos qual chave conhecida está contida no texto.
    """
    for chave, cor in CORES_NOTA.items():
        if chave in nota:
            return cor
    return "#7f8c8d"  # cinza padrão


class AppSenhas:
    """Classe que monta e controla toda a janela da aplicação."""

    def __init__(self, raiz):
        self.raiz = raiz
        self.raiz.title("Ferramenta de Senhas — HackoonSpace")
        self.raiz.geometry("560x680")
        self.raiz.minsize(560, 680)  # tamanho mínimo, mas pode aumentar
        self.raiz.resizable(True, True)

        # Carrega a wordlist uma vez (pode não existir, e tudo bem)
        self.wordlist = analisador.carregar_wordlist()

        # Sistema de abas: uma para analisar, outra para gerar
        abas = ttk.Notebook(raiz)
        abas.pack(fill="both", expand=True, padx=10, pady=10)

        self.aba_analisar = ttk.Frame(abas)
        self.aba_gerar = ttk.Frame(abas)
        abas.add(self.aba_analisar, text="  Analisar  ")
        abas.add(self.aba_gerar, text="  Gerar  ")

        self._montar_aba_analisar()
        self._montar_aba_gerar()

    # ------------------------------------------------------------------
    # ABA 1: ANALISAR
    # ------------------------------------------------------------------
    def _montar_aba_analisar(self):
        frame = self.aba_analisar

        titulo = ttk.Label(frame, text="Analisar força de uma senha",
                           font=("Helvetica", 14, "bold"))
        titulo.pack(pady=(15, 10))

        ttk.Label(frame, text="Digite a senha:").pack(anchor="w", padx=20)

        # Campo de senha + botão de mostrar/ocultar
        linha = ttk.Frame(frame)
        linha.pack(fill="x", padx=20, pady=5)

        self.entrada_senha = ttk.Entry(linha, show="*", font=("Courier", 12))
        self.entrada_senha.pack(side="left", fill="x", expand=True)
        # Atualiza a análise a cada tecla digitada
        self.entrada_senha.bind("<KeyRelease>", lambda e: self.analisar())

        self.mostrar_senha = tk.BooleanVar(value=False)
        ttk.Checkbutton(linha, text="Mostrar", variable=self.mostrar_senha,
                       command=self._alternar_visibilidade).pack(side="left", padx=(8, 0))

        # Barra de força (um Canvas colorido)
        self.canvas_barra = tk.Canvas(frame, height=24, bg="#ecf0f1",
                                     highlightthickness=1,
                                     highlightbackground="#bdc3c7")
        self.canvas_barra.pack(fill="x", padx=20, pady=(15, 5))

        self.label_nota = ttk.Label(frame, text="—",
                                    font=("Helvetica", 12, "bold"))
        self.label_nota.pack()

        # Área de detalhes (texto). Usa fill+expand para ocupar o espaço
        # disponível, e a altura é ajustada dinamicamente em cada análise
        # (ver _escrever_detalhes) para caber todo o conteúdo sem scroll.
        self.texto_detalhes = tk.Text(frame, height=16, width=56,
                                      font=("Courier", 10), state="disabled",
                                      bg="#f8f9fa", relief="flat", wrap="word")
        self.texto_detalhes.pack(padx=20, pady=10, fill="both", expand=True)

    def _alternar_visibilidade(self):
        """Mostra ou oculta os caracteres da senha."""
        if self.mostrar_senha.get():
            self.entrada_senha.config(show="")
        else:
            self.entrada_senha.config(show="*")

    def analisar(self):
        """Chamado a cada tecla: analisa a senha e atualiza a tela."""
        senha = self.entrada_senha.get()

        if not senha:
            self.canvas_barra.delete("all")
            self.label_nota.config(text="—", foreground="#7f8c8d")
            self._escrever_detalhes("")
            return

        # Aqui está a mágica: toda a lógica vem do módulo pronto
        resultado = analisador.analisar_senha(senha, self.wordlist)

        # Atualiza a barra colorida proporcional à entropia EFETIVA
        # (a real, já descontados os padrões previsíveis).
        # Limitamos em 80 bits = barra cheia, só para efeito visual.
        cor = cor_da_nota(resultado["nota"])
        largura_total = self.canvas_barra.winfo_width()
        proporcao = min(resultado["entropia_efetiva"] / 80.0, 1.0)
        self.canvas_barra.delete("all")
        self.canvas_barra.create_rectangle(
            0, 0, largura_total * proporcao, 24, fill=cor, width=0
        )

        self.label_nota.config(text=resultado["nota"], foreground=cor)

        # Monta o texto de detalhes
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

        if resultado["vazada"] is None:
            status_vazamento = "não verificado (rockyou.txt ausente)"
        elif resultado["vazada"]:
            status_vazamento = "SIM — encontrada em vazamentos!"
        else:
            status_vazamento = "não encontrada em vazamentos"

        linhas = [
            f"Tamanho:          {resultado['tamanho']} caracteres",
            f"Composição:       {', '.join(tipos) if tipos else 'nenhuma'}",
            f"Entropia:         {resultado['entropia']:.1f} bits",
        ]

        # Mostra a entropia real só quando padrões a reduziram
        if resultado["penalidade_padroes"] > 0:
            linhas.append(
                f"Entropia real:    {resultado['entropia_efetiva']:.1f} bits "
                f"(reduzida por padrões)"
            )

        linhas.append(f"Tempo p/ quebrar: {resultado['tempo_quebra']}")
        linhas.append(f"Vazamento:        {status_vazamento}")

        # Lista os padrões previsíveis encontrados, se houver
        if resultado["padroes_encontrados"]:
            linhas.append("")
            linhas.append("Padrões previsíveis:")
            for p in resultado["padroes_encontrados"]:
                linhas.append(f"  ! {p}")

        linhas.append("")
        linhas.append("Sugestões:")
        for s in resultado["sugestoes"]:
            linhas.append(f"  - {s}")

        self._escrever_detalhes("\n".join(linhas))

    def _escrever_detalhes(self, texto):
        """
        Atualiza a caixa de texto (que fica travada para edição) e ajusta
        a altura dela ao conteúdo, para não precisar de scroll.
        """
        self.texto_detalhes.config(state="normal")
        self.texto_detalhes.delete("1.0", "end")
        self.texto_detalhes.insert("1.0", texto)

        # Ajusta a altura ao número de linhas do texto (mínimo 16 linhas),
        # assim todo o conteúdo aparece sem precisar rolar.
        num_linhas = texto.count("\n") + 1
        self.texto_detalhes.config(height=max(16, num_linhas + 1))

        self.texto_detalhes.config(state="disabled")

    # ------------------------------------------------------------------
    # ABA 2: GERAR
    # ------------------------------------------------------------------
    def _montar_aba_gerar(self):
        frame = self.aba_gerar

        titulo = ttk.Label(frame, text="Gerar senha segura",
                           font=("Helvetica", 14, "bold"))
        titulo.pack(pady=(15, 10))

        # Controle de tamanho com um slider
        frame_tam = ttk.Frame(frame)
        frame_tam.pack(fill="x", padx=20, pady=5)

        self.label_tamanho = ttk.Label(frame_tam, text="Tamanho: 16")
        self.label_tamanho.pack(anchor="w")

        self.slider_tamanho = ttk.Scale(frame_tam, from_=4, to=40,
                                        orient="horizontal",
                                        command=self._atualizar_label_tamanho)
        self.slider_tamanho.set(16)
        self.slider_tamanho.pack(fill="x")

        # Checkboxes dos tipos de caractere
        self.var_min = tk.BooleanVar(value=True)
        self.var_mai = tk.BooleanVar(value=True)
        self.var_num = tk.BooleanVar(value=True)
        self.var_sim = tk.BooleanVar(value=True)

        frame_tipos = ttk.LabelFrame(frame, text="Incluir")
        frame_tipos.pack(fill="x", padx=20, pady=10)

        ttk.Checkbutton(frame_tipos, text="Letras minúsculas (a-z)",
                       variable=self.var_min).pack(anchor="w", padx=10, pady=2)
        ttk.Checkbutton(frame_tipos, text="Letras maiúsculas (A-Z)",
                       variable=self.var_mai).pack(anchor="w", padx=10, pady=2)
        ttk.Checkbutton(frame_tipos, text="Números (0-9)",
                       variable=self.var_num).pack(anchor="w", padx=10, pady=2)
        ttk.Checkbutton(frame_tipos, text="Símbolos (!@#...)",
                       variable=self.var_sim).pack(anchor="w", padx=10, pady=2)

        # Botão de gerar
        ttk.Button(frame, text="Gerar senha",
                  command=self.gerar).pack(pady=10)

        # Campo onde a senha gerada aparece
        self.entrada_gerada = ttk.Entry(frame, font=("Courier", 13),
                                       justify="center")
        self.entrada_gerada.pack(fill="x", padx=20, pady=5)

        self.label_entropia_gerada = ttk.Label(frame, text="",
                                               font=("Helvetica", 10))
        self.label_entropia_gerada.pack()

        # Botão de copiar
        ttk.Button(frame, text="Copiar",
                  command=self.copiar).pack(pady=5)

    def _atualizar_label_tamanho(self, valor):
        """Atualiza o rótulo do slider conforme ele é arrastado."""
        self.label_tamanho.config(text=f"Tamanho: {int(float(valor))}")

    def gerar(self):
        """Gera uma senha com as opções escolhidas e a exibe."""
        tamanho = int(self.slider_tamanho.get())

        try:
            senha, entropia = gerador.gerar_com_relatorio(
                tamanho=tamanho,
                usar_minusculas=self.var_min.get(),
                usar_maiusculas=self.var_mai.get(),
                usar_numeros=self.var_num.get(),
                usar_simbolos=self.var_sim.get(),
            )
        except ValueError as e:
            messagebox.showerror("Erro", str(e))
            return

        self.entrada_gerada.delete(0, "end")
        self.entrada_gerada.insert(0, senha)
        self.label_entropia_gerada.config(
            text=f"Entropia: {entropia:.1f} bits"
        )

    def copiar(self):
        """Copia a senha gerada para a área de transferência."""
        senha = self.entrada_gerada.get()
        if senha:
            self.raiz.clipboard_clear()
            self.raiz.clipboard_append(senha)
            messagebox.showinfo("Copiado", "Senha copiada para a área de transferência!")


def main():
    raiz = tk.Tk()
    app = AppSenhas(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
