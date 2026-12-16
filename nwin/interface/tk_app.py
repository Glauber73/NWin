"""INTERFACE (GUI pura) — Tkinter da stdlib, zero navegador, zero dependências.

Abas da fundação: Log, IA, Agente, Biblioteca, Relatórios.
Todas usam os mesmos serviços do NÚCLEO; nenhuma lógica de negócio aqui.
"""
from __future__ import annotations

import json
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from ..nucleo.coordenacao import Ciclo
from ..armazenamento.base import Base
from .agente import Agente

CORES = {
    "fundo": "#1e1e2e", "painel": "#181825", "superficie": "#313244",
    "texto": "#cdd6f4", "subtexto": "#a6adc8", "mudo": "#6c7086",
    "destaque": "#89b4fa", "verde": "#a6e3a1", "vermelho": "#f38ba8",
    "amarelo": "#f9e2af", "ativo": "#45475a",
}
MONO_CANDIDATAS = ("Cascadia Mono", "Consolas", "JetBrains Mono", "DejaVu Sans Mono",
                   "Liberation Mono", "Noto Sans Mono", "Courier")
SANS_CANDIDATAS = ("Segoe UI", "Ubuntu", "DejaVu Sans", "Noto Sans", "Helvetica")


def _resolver_familia(preferidas: tuple[str, ...]) -> str:
    import tkinter.font as tkfont

    disponiveis = set(tkfont.families())
    for nome in preferidas:
        if nome in disponiveis:
            return nome
    return preferidas[-1]


def _raiz_padrao() -> str:
    return os.environ.get("PROJETO_HOME", os.path.expanduser("~/NWin"))


class NWinApp(tk.Tk):
    def __init__(self, raiz: str | None = None) -> None:
        super().__init__()
        self._f_sans = _resolver_familia(SANS_CANDIDATAS)
        self._f_mono = _resolver_familia(MONO_CANDIDATAS)
        self.title("NWin")
        self.geometry("1080x680")
        self.configure(bg=CORES["fundo"])
        self.caminho_base = raiz or _raiz_padrao()
        self.agente = Agente(self.caminho_base)
        self.ciclo: Ciclo = self.agente.ciclo
        self.sha_atual: str | None = None
        self.ultima_sintese: dict | None = None
        self._montar()
        self._mostrar("log")

    def _sans(self, *resto: object) -> tuple:
        return (self._f_sans,) + resto

    def _mono(self, *resto: object) -> tuple:
        return (self._f_mono,) + resto

    def _montar(self) -> None:
        lateral = tk.Frame(self, bg=CORES["painel"], width=190)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Label(lateral, text="  NWin", font=self._sans(16, "bold"),
                 fg=CORES["texto"], bg=CORES["painel"], anchor="w").pack(fill="x", pady=(18, 4))
        tk.Label(lateral, text="  o dicionário é o produto", font=self._sans(8,),
                 fg=CORES["mudo"], bg=CORES["painel"], anchor="w").pack(fill="x", pady=(0, 18))
        self._botoes: dict[str, tk.Button] = {}
        for chave, rotulo in (("log", "Log de Execução"), ("ia", "IA"),
                              ("agente", "CLI / Agente"), ("biblioteca", "Biblioteca"),
                              ("relatorios", "Relatórios")):
            b = tk.Button(lateral, text=rotulo, font=self._sans(10,), anchor="w", bd=0,
                          fg=CORES["subtexto"], bg=CORES["painel"],
                          activebackground=CORES["ativo"], activeforeground=CORES["texto"],
                          command=lambda c=chave: self._mostrar(c))
            b.pack(fill="x", padx=8, pady=2, ipady=7)
            self._botoes[chave] = b
        tk.Button(lateral, text="Sair", font=self._sans(10,), anchor="w", bd=0,
                  fg=CORES["mudo"], bg=CORES["painel"],
                  activebackground=CORES["ativo"], activeforeground=CORES["texto"],
                  command=self.destroy).pack(side="bottom", fill="x", padx=8, pady=8, ipady=7)

        self.painel = tk.Frame(self, bg=CORES["fundo"])
        self.painel.pack(side="right", fill="both", expand=True)
        self.abas: dict[str, tk.Frame] = {}
        self._aba_log()
        self._aba_ia()
        self._aba_agente()
        self._aba_biblioteca()
        self._aba_relatorios()

    def _cabecalho(self, pai: tk.Frame, titulo: str) -> None:
        topo = tk.Frame(pai, bg=CORES["fundo"])
        topo.pack(fill="x", padx=16, pady=(14, 6))
        tk.Label(topo, text=titulo, font=self._sans(13, "bold"),
                 fg=CORES["texto"], bg=CORES["fundo"]).pack(side="left")

    def _texto(self, pai: tk.Frame, altura: int | None = None) -> ScrolledText:
        kwargs = dict(font=self._mono(10,), fg=CORES["texto"], bg=CORES["painel"],
                      insertbackground=CORES["texto"], bd=0, relief="flat", wrap="word",
                      selectbackground=CORES["ativo"])
        if altura:
            kwargs["height"] = altura
        t = ScrolledText(pai, **kwargs)
        t.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        t.tag_configure("verde", foreground=CORES["verde"])
        t.tag_configure("vermelho", foreground=CORES["vermelho"])
        t.tag_configure("amarelo", foreground=CORES["amarelo"])
        t.tag_configure("destaque", foreground=CORES["destaque"])
        t.tag_configure("mudo", foreground=CORES["mudo"])
        t.configure(state="disabled")
        return t

    def _aba_log(self) -> None:
        aba = tk.Frame(self.painel, bg=CORES["fundo"])
        self.abas["log"] = aba
        self._cabecalho(aba, "Log de Execução")
        barra = tk.Frame(aba, bg=CORES["fundo"])
        barra.pack(fill="x", padx=16, pady=(0, 8))
        tk.Button(barra, text="Analisar .exe…", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["fundo"], bg=CORES["destaque"], activebackground=CORES["texto"],
                  command=self._analisar_arquivo).pack(side="left")
        self.log_lbl_prog = tk.Label(barra, text="", font=self._mono(9,),
                                     fg=CORES["mudo"], bg=CORES["fundo"])
        self.log_lbl_prog.pack(side="left", padx=12)
        self.log_txt = self._texto(aba)
        self._log("NWin pronto. A análise estática nunca executa o alvo.\n"
                  "Use “Analisar .exe…” para catalogar um programa.\n", "mudo")

    def _log(self, texto: str, tag: str | None = None) -> None:
        self.log_txt.configure(state="normal")
        if tag:
            self.log_txt.insert("end", texto + "\n", tag)
        else:
            self.log_txt.insert("end", texto + "\n")
        self.log_txt.see("end")
        self.log_txt.configure(state="disabled")

    def _aba_ia(self) -> None:
        aba = tk.Frame(self.painel, bg=CORES["fundo"])
        self.abas["ia"] = aba
        self._cabecalho(aba, "IA — o que a Tríade está fazendo")
        barra = tk.Frame(aba, bg=CORES["fundo"])
        barra.pack(fill="x", padx=16, pady=(0, 8))
        tk.Button(barra, text="Sintetizar", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["fundo"], bg=CORES["verde"], activebackground=CORES["texto"],
                  command=self._sintetizar_atual).pack(side="left")
        self.ia_lbl = tk.Label(barra, text="nenhum programa selecionado",
                               font=self._mono(9,), fg=CORES["mudo"], bg=CORES["fundo"])
        self.ia_lbl.pack(side="left", padx=12)
        self.ia_txt = self._texto(aba)

    def _aba_agente(self) -> None:
        aba = tk.Frame(self.painel, bg=CORES["fundo"])
        self.abas["agente"] = aba
        self._cabecalho(aba, "CLI / Agente")
        self.agente_txt = self._texto(aba, altura=10)
        self._agente_dizer("agente", "Olá! Digite “ajuda” para ver os comandos.\n"
                                     "Eu uso exatamente os mesmos serviços da GUI e do terminal.")
        entrada = tk.Frame(aba, bg=CORES["fundo"])
        entrada.pack(fill="x", padx=16, pady=(0, 14))
        self.agente_entry = tk.Entry(entrada, font=self._mono(11,), fg=CORES["texto"],
                                     bg=CORES["painel"], insertbackground=CORES["texto"],
                                     bd=0, relief="flat")
        self.agente_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.agente_entry.bind("<Return>", lambda e: self._agente_enviar())
        tk.Button(entrada, text="Enviar ▸", font=self._sans(10, "bold"), bd=0, padx=16, pady=8,
                  fg=CORES["fundo"], bg=CORES["destaque"], activebackground=CORES["texto"],
                  command=self._agente_enviar).pack(side="right")

    def _agente_dizer(self, quem: str, texto: str) -> None:
        cor = {"voce": "destaque", "agente": None, "erro": "vermelho"}.get(quem)
        prefixo = {"voce": "❯ ", "agente": "◆ ", "erro": "✖ "}.get(quem, "")
        self.agente_txt.configure(state="normal")
        self.agente_txt.insert("end", prefixo + texto + "\n\n", cor)
        self.agente_txt.see("end")
        self.agente_txt.configure(state="disabled")

    def _agente_enviar(self) -> None:
        texto = self.agente_entry.get().strip()
        if not texto:
            return
        self.agente_entry.delete(0, "end")
        self._agente_dizer("voce", texto)
        resposta = self.agente.executar(texto)
        self._agente_dizer("erro" if resposta.startswith("erro:") else "agente", resposta)

    def _aba_biblioteca(self) -> None:
        aba = tk.Frame(self.painel, bg=CORES["fundo"])
        self.abas["biblioteca"] = aba
        self._cabecalho(aba, "Biblioteca — Dicionário de Necessidades")
        barra = tk.Frame(aba, bg=CORES["fundo"])
        barra.pack(fill="x", padx=16, pady=(0, 8))
        tk.Button(barra, text="Atualizar", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["texto"], bg=CORES["superficie"], activebackground=CORES["ativo"],
                  command=self._biblioteca_atualizar).pack(side="left")
        tk.Button(barra, text="Selecionar", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["fundo"], bg=CORES["destaque"], activebackground=CORES["texto"],
                  command=self._biblioteca_selecionar).pack(side="left", padx=8)
        self.bib_lista = tk.Listbox(aba, font=self._mono(10,), fg=CORES["texto"],
                                    bg=CORES["painel"], bd=0, relief="flat",
                                    selectbackground=CORES["ativo"], activestyle="none")
        self.bib_lista.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    def _aba_relatorios(self) -> None:
        aba = tk.Frame(self.painel, bg=CORES["fundo"])
        self.abas["relatorios"] = aba
        self._cabecalho(aba, "Relatórios — evidências imutáveis")
        barra = tk.Frame(aba, bg=CORES["fundo"])
        barra.pack(fill="x", padx=16, pady=(0, 8))
        tk.Button(barra, text="Atualizar", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["texto"], bg=CORES["superficie"], activebackground=CORES["ativo"],
                  command=self._relatorios_atualizar).pack(side="left")
        tk.Button(barra, text="Ver", font=self._sans(10,), bd=0, padx=14, pady=6,
                  fg=CORES["texto"], bg=CORES["superficie"], activebackground=CORES["ativo"],
                  command=self._relatorios_ver).pack(side="left", padx=8)
        self.rel_lista = tk.Listbox(aba, font=self._mono(10,), fg=CORES["texto"],
                                    bg=CORES["painel"], bd=0, relief="flat",
                                    selectbackground=CORES["ativo"], activestyle="none")
        self.rel_lista.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    def _mostrar(self, chave: str) -> None:
        for c, b in self._botoes.items():
            cor = CORES["ativo"] if c == chave else CORES["painel"]
            b.configure(bg=cor, fg=CORES["texto"] if c == chave else CORES["subtexto"])
        aba = self.abas[chave]
        aba.pack(fill="both", expand=True)
        for outra in self.abas.values():
            if outra is not aba:
                outra.pack_forget()
        if chave == "biblioteca":
            self._biblioteca_atualizar()
        elif chave == "relatorios":
            self._relatorios_atualizar()

    def _analisar_arquivo(self) -> None:
        caminho = filedialog.askopenfilename(title="Programa a analisar",
                                             filetypes=[("Executáveis", "*.exe *.dll"), ("Todos", "*.*")])
        if not caminho:
            return
        try:
            d = self.ciclo.analisar(caminho)
        except Exception as e:
            self._log(f"✖ falha na análise: {e}", "vermelho")
            return
        self.sha_atual = d["programa"]["sha256"]
        self.ultima_sintese = None
        self.log_lbl_prog.configure(text=f"{Path(caminho).name} · {self.sha_atual[:12]}")
        self.ia_lbl.configure(text=self.sha_atual[:12])
        self._log(f"✔ analisado: {Path(caminho).name}", "verde")
        self._log(f"  sha256: {self.sha_atual}")
        for n in d["necessidades"]:
            self._log(f"  necessidade: {n['id']} [{n['estado']}] conf={n['confianca']}")
        self._log(f"  execution_performed: {d['analise']['execution_performed']}")

    def _sintetizar_atual(self) -> None:
        if not self.sha_atual:
            messagebox.showinfo("NWin", "Analise um programa primeiro (aba Log).")
            return
        try:
            d = self.ciclo.sintetizar(self.sha_atual)
        except Exception as e:
            messagebox.showerror("NWin", f"falha na síntese: {e}")
            return
        self.ultima_sintese = d
        self._render_ia(d)

    def _render_ia(self, d: dict) -> None:
        dec, sim = d["decisao"], d["simulacao"]
        self.ia_txt.configure(state="normal")
        self.ia_txt.delete("1.0", "end")
        def w(texto: str, tag: str | None = None) -> None:
            self.ia_txt.insert("end", texto + "\n", tag)
        w("─" * 66)
        w("  DECISÃO DA TRÍADE", "destaque")
        w("─" * 66)
        if dec["abstencao"]:
            w(f"  abstenção honesta: {dec['abstencao']['motivo']}", "amarelo")
            w(f"  detalhe: {dec['abstencao']['detalhe']}", "mudo")
        else:
            w(f"  escolha: {dec['escolha']}  [{dec['estado']}]", "verde")
        w(f"  entropia H(P): {dec['h_p']}")
        w("")
        w("  hipóteses em disputa:", "destaque")
        maior = max((h["P"] for h in dec["hipoteses"]), default=0.0) or 1.0
        for h in dec["hipoteses"]:
            barra = "▓" * int(round(h["P"] / maior * 24)).__int__()
            w(f"    {h['runner']:<22} {barra:<24} P={h['P']:.3f}  score={h['score']}")
        w("")
        w("─" * 66)
        w(f"  SIMULAÇÃO PRÉ-VOO: {sim['veredito']}",
          "verde" if sim["veredito"] == "PASS" else
          "vermelho" if sim["veredito"] == "FAIL" else "amarelo")
        w("─" * 66)
        for a in sim["avisos"]:
            w(f"  ⚠ {a}", "amarelo")
        for c in sim["condenacoes"]:
            w(f"  ✖ runner condenado pela memória: {c}", "vermelho")
        for n in sim["nao_cobertos"]:
            w(f"  ◦ sem cura conhecida: {n}", "mudo")
        w("")
        w("  átomos da base N1:", "destaque")
        for a in d["sintese"]["atomos"]:
            w(f"    {a['op']:<9} {a['valor']:<14} [{a['estado']}]  ← {a['alvo']}", None)
        if d["sintese"]["runner"]:
            r = d["sintese"]["runner"]
            w(f"    runner     {r['escolha'] or '(abstenção)'}  [{r['estado']}]")
        self.ia_txt.configure(state="disabled")

    def _biblioteca_atualizar(self) -> None:
        self.bib_lista.delete(0, "end")
        for p in self.ciclo.dicionario.base.listar_programas():
            self.bib_lista.insert("end",
                                  f"{p['sha256'][:12]}  execuções={p['execucoes']}  sintese={'✔' if p['sintese'] else '—'}")

    def _biblioteca_selecionar(self) -> None:
        sel = self.bib_lista.curselection()
        if not sel:
            messagebox.showinfo("NWin", "Selecione um programa na lista.")
            return
        sha12 = self.bib_lista.get(sel[0]).split()[0]
        for p in self.ciclo.dicionario.base.listar_programas():
            if p["sha256"].startswith(sha12):
                self.sha_atual = p["sha256"]
                self.ia_lbl.configure(text=sha12)
                self.log_lbl_prog.configure(text=f"{sha12} · da biblioteca")
                self._mostrar("ia")
                self._sintetizar_atual()
                return

    def _relatorios_atualizar(self) -> None:
        self.rel_lista.delete(0, "end")
        for r in self.ciclo.dicionario.base.listar_relatorios():
            self.rel_lista.insert("end", r.name)

    def _relatorios_ver(self) -> None:
        sel = self.rel_lista.curselection()
        if not sel:
            messagebox.showinfo("NWin", "Selecione um relatório na lista.")
            return
        caminho = self.ciclo.dicionario.base.raiz / "relatorios" / self.rel_lista.get(sel[0])
        janela = tk.Toplevel(self)
        janela.title(caminho.name)
        janela.geometry("720x520")
        janela.configure(bg=CORES["fundo"])
        t = self._texto(janela)
        t.configure(state="normal")
        t.insert("1.0", json.dumps(json.loads(caminho.read_text(encoding="utf-8")),
                                   ensure_ascii=False, indent=2))
        t.configure(state="disabled")


def main(argv: list[str] | None = None) -> int:
    raiz = None
    if argv:
        raiz = argv[0]
    app = NWinApp(raiz)
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
