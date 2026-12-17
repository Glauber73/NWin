"""INTERFACE (GUI Qt) — PyQt6 nativo, sem QtWebEngine, sem navegador.

Design destilado da Nova Interface do acervo (nanoUI): sidebar com LED,
barra de comandos, temas e rodapé de telemetria — reescrito em widgets
nativos. Mesmas abas da fundação: Log, IA, Agente, Biblioteca, Relatórios.
Nenhuma lógica de negócio aqui: tudo passa pelo Agente e pelo Ciclo.
"""
from __future__ import annotations

import html
import json
import os
import shutil
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QFontDatabase, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout,
    QHeaderView, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox,
    QPlainTextEdit, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from .. import capacidades
from ..nucleo.coordenacao import Ciclo
from .agente import Agente


def detectar_runners() -> list[str]:
    achados: list[str] = []
    for familia, rotulo in (("wine", "wine:system"), ("proton", "proton:detectado")):
        for binario in ("wine", "wine64", "umu-run", "proton"):
            if shutil.which(binario):
                if rotulo not in achados:
                    achados.append(rotulo)
                break
    return ["auto (Tríade)"] + achados

TEMAS: dict[str, dict[str, str]] = {
    "Estrelar": {
        "fundo": "#1e1e2e", "painel": "#181825", "superficie": "#313244",
        "texto": "#cdd6f4", "subtexto": "#a6adc8", "mudo": "#6c7086",
        "destaque": "#89b4fa", "destaque2": "#cba6f7", "verde": "#a6e3a1",
        "vermelho": "#f38ba8", "amarelo": "#f9e2af", "ativo": "#45475a",
        "borda": "#45475a", "fundo_botao": "#f5f5fa",
    },
    "Noite": {
        "fundo": "#080c1e", "painel": "#0a0f26", "superficie": "#141b3c",
        "texto": "#dbe4ff", "subtexto": "#9fb0e8", "mudo": "#5e6ca8",
        "destaque": "#60a5fa", "destaque2": "#a78bfa", "verde": "#6ee7b7",
        "vermelho": "#fb7185", "amarelo": "#fcd34d", "ativo": "#1e2a55",
        "borda": "#1e2a55", "fundo_botao": "#eef2ff",
    },
    "Escuro": {
        "fundo": "#121216", "painel": "#0e0e11", "superficie": "#232329",
        "texto": "#e6e6ec", "subtexto": "#a9a9b6", "mudo": "#6a6a78",
        "destaque": "#4dabf7", "destaque2": "#818cf8", "verde": "#69db7c",
        "vermelho": "#ff6b6b", "amarelo": "#ffd43b", "ativo": "#32323c",
        "borda": "#32323c", "fundo_botao": "#f1f1f4",
    },
    "Verde": {
        "fundo": "#0e1713", "painel": "#0a120e", "superficie": "#16241d",
        "texto": "#d5f0e1", "subtexto": "#9ccdb2", "mudo": "#5d8a74",
        "destaque": "#34d399", "destaque2": "#38bdf8", "verde": "#6ee7b7",
        "vermelho": "#f87171", "amarelo": "#fbbf24", "ativo": "#1d352a",
        "borda": "#1d352a", "fundo_botao": "#ecfdf5",
    },
    "Pastel": {
        "fundo": "#242438", "painel": "#1d1d2e", "superficie": "#353552",
        "texto": "#f2e9ff", "subtexto": "#c9b8f0", "mudo": "#8a7cb8",
        "destaque": "#a78bfa", "destaque2": "#f5c2e7", "verde": "#a6e3a1",
        "vermelho": "#f38ba8", "amarelo": "#f9e2af", "ativo": "#454571",
        "borda": "#454571", "fundo_botao": "#faf5ff",
    },
    "Claro": {
        "fundo": "#f4f6f9", "painel": "#ffffff", "superficie": "#e2e8f0",
        "texto": "#1e293b", "subtexto": "#475569", "mudo": "#94a3b8",
        "destaque": "#0284c7", "destaque2": "#4f46e5", "verde": "#059669",
        "vermelho": "#dc2626", "amarelo": "#b45309", "ativo": "#cbd5e1",
        "borda": "#cbd5e1", "fundo_botao": "#0f172a",
    },
}

MONO_CANDIDATAS = ("Cascadia Mono", "Consolas", "JetBrains Mono", "DejaVu Sans Mono",
                   "Liberation Mono", "Noto Sans Mono", "Courier New")
SANS_CANDIDATAS = ("Segoe UI", "Ubuntu", "Noto Sans", "DejaVu Sans", "Helvetica")


def _familia(preferidas: tuple[str, ...]) -> str:
    try:
        disponiveis = set(QFontDatabase.families())
    except TypeError:
        disponiveis = set(QFontDatabase().families())
    for nome in preferidas:
        if nome in disponiveis:
            return nome
    return preferidas[-1]


def _raiz_padrao() -> str:
    return os.environ.get("PROJETO_HOME", os.path.expanduser("~/NWin"))


class JanelaRelatorio(QDialog):
    def __init__(self, pai: QWidget, caminho: Path, t: dict[str, str]) -> None:
        super().__init__(pai)
        self.setWindowTitle(caminho.name)
        self.resize(760, 560)
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        t_txt = QPlainTextEdit()
        t_txt.setReadOnly(True)
        t_txt.setStyleSheet(f"QPlainTextEdit {{ background: {t['painel']}; color: {t['texto']};"
                            f" border: none; font-family: '{t['_mono']}'; font-size: 12px; }}")
        try:
            conteudo = json.dumps(json.loads(caminho.read_text(encoding="utf-8")),
                                  ensure_ascii=False, indent=2)
        except Exception as e:
            conteudo = f"falha ao ler relatório: {e}"
        t_txt.setPlainText(conteudo)
        v.addWidget(t_txt)


class TrabalhoExecucao(QThread):
    """A cadeia completa (analisar → sintetizar → executar) fora da thread da UI."""
    linha = pyqtSignal(str, str)
    concluido = pyqtSignal(dict)
    falhou = pyqtSignal(str)

    def __init__(self, ciclo: Ciclo, alvo: str, candidatos: list[str] | None = None,
                 limite_s: float = 120.0, pai=None) -> None:
        super().__init__(pai)
        self.ciclo = ciclo
        self.alvo = alvo
        self.candidatos = candidatos
        self.limite_s = limite_s

    def run(self) -> None:
        try:
            self.linha.emit(f"rota: análise estática de {Path(self.alvo).name}", "destaque")
            analise = self.ciclo.analisar(self.alvo)
            sha = analise["programa"]["sha256"]
            self.linha.emit(f"sha256 {sha}", "mudo")
            for n in analise["necessidades"]:
                self.linha.emit(f"necessidade {n['id']} [{n['estado']}] conf={n['confianca']}", "mudo")
            self.linha.emit("rota: julgamento da Tríade", "destaque")
            julgado = self.ciclo.sintetizar(sha, self.candidatos)
            dec = julgado["decisao"]
            if dec["abstencao"]:
                self.linha.emit(f"abstenção honesta: {dec['abstencao']['motivo']} — {dec['abstencao']['detalhe']}", "amarelo")
            else:
                self.linha.emit(f"escolha: {dec['escolha']} [{dec['estado']}]", "verde")
            self.linha.emit(f"pré-voo: {julgado['simulacao']['veredito']}", "destaque")
            for a in julgado["simulacao"]["avisos"]:
                self.linha.emit(f"aviso: {a}", "amarelo")
            self.linha.emit("rota: execução real", "destaque")
            fecho = self.ciclo.executar(sha, alvo=self.alvo, limite_s=self.limite_s)
            if not fecho.get("execution_performed"):
                self.linha.emit(f"execução não realizada: {fecho.get('motivo')}", "amarelo")
                self.concluido.emit({"sha": sha, "fecho": fecho, "julgado": julgado})
                return
            ex = fecho["execucao"]
            tag = {"ok": "verde", "ok-ressalvas": "amarelo", "fail": "vermelho"}.get(ex["desfecho"], "texto")
            self.linha.emit(f"desfecho: {ex['desfecho']} em {ex['segundos']}s", tag)
            if ex.get("assinatura"):
                self.linha.emit(f"assinatura: {ex['assinatura']}", "amarelo")
            for r in ex.get("ressalvas", []):
                self.linha.emit(f"ressalva: {r}", "mudo")
            for l in ex.get("cauda_do_log", [])[-12:]:
                self.linha.emit(f"  | {l}", "mudo")
            self.concluido.emit({"sha": sha, "fecho": fecho, "julgado": julgado})
        except Exception as e:
            self.falhou.emit(str(e))


class NWinQt(QMainWindow):
    def __init__(self, raiz: str | None = None) -> None:
        super().__init__()
        self.setWindowTitle("NWin")
        self.resize(1180, 720)
        self.caminho_base = raiz or _raiz_padrao()
        self.agente = Agente(self.caminho_base)
        self.ciclo: Ciclo = self.agente.ciclo
        self.sha_atual: str | None = None

        self.t_nome = "Estrelar"
        self._f_sans = _familia(SANS_CANDIDATAS)
        self._f_mono = _familia(MONO_CANDIDATAS)

        central = QWidget()
        self.setCentralWidget(central)
        grade = QGridLayout(central)
        grade.setContentsMargins(0, 0, 0, 0)
        grade.setSpacing(0)
        grade.addWidget(self._montar_lateral(), 0, 0)
        self.pilha = QStackedWidget()
        grade.addWidget(self.pilha, 0, 1)
        grade.addWidget(self._montar_rodape(), 1, 0, 1, 2)

        self._aba_log()
        self._aba_ia()
        self._aba_agente()
        self._aba_biblioteca()
        self._aba_relatorios()
        self._temas_combo = QComboBox()
        for nome in TEMAS:
            self._temas_combo.addItem(nome)
        self._temas_combo.setCurrentText(self.t_nome)
        self._temas_combo.currentTextChanged.connect(self._aplicar_tema)
        self._lateral_layout.insertWidget(self._lateral_layout.count() - 2, self._temas_combo)
        QShortcut(QKeySequence("Ctrl+1"), self, activated=lambda: self._mostrar("log"))
        QShortcut(QKeySequence("Ctrl+2"), self, activated=lambda: self._mostrar("ia"))
        QShortcut(QKeySequence("Ctrl+3"), self, activated=lambda: self._mostrar("agente"))
        QShortcut(QKeySequence("Ctrl+4"), self, activated=lambda: self._mostrar("biblioteca"))
        QShortcut(QKeySequence("Ctrl+5"), self, activated=lambda: self._mostrar("relatorios"))
        self._aplicar_tema(self.t_nome)
        self._mostrar("log")

    def t(self) -> dict[str, str]:
        return TEMAS[self.t_nome]

    def _montar_lateral(self) -> QFrame:
        lateral = QFrame()
        lateral.setObjectName("lateral")
        lateral.setFixedWidth(210)
        v = QVBoxLayout(lateral)
        v.setContentsMargins(14, 18, 14, 14)
        v.setSpacing(6)
        logo = QLabel("NWin")
        logo.setObjectName("logo")
        lema = QLabel("o dicionário é o produto")
        lema.setObjectName("lema")
        v.addWidget(logo)
        v.addWidget(lema)
        v.addSpacing(14)
        self._lateral_layout = v
        self._nav: dict[str, QPushButton] = {}
        for chave, rotulo, atalho in (("log", "Log de Execução", "Ctrl+1"),
                                      ("ia", "IA", "Ctrl+2"),
                                      ("agente", "CLI / Agente", "Ctrl+3"),
                                      ("biblioteca", "Biblioteca", "Ctrl+4"),
                                      ("relatorios", "Relatórios", "Ctrl+5")):
            b = QPushButton(f"{rotulo}   {atalho.split('+')[1]}")
            b.setCheckable(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, c=chave: self._mostrar(c))
            b.setObjectName("nav")
            v.addWidget(b)
            self._nav[chave] = b
        self.led = QLabel("● pronto")
        self.led.setObjectName("led")
        v.addStretch(1)
        v.addWidget(self.led)
        sair = QPushButton("Sair")
        sair.setObjectName("nav")
        sair.clicked.connect(self.close)
        v.addWidget(sair)
        return lateral

    def _montar_rodape(self) -> QFrame:
        rodape = QFrame()
        rodape.setObjectName("rodape")
        rodape.setFixedHeight(28)
        h = QHBoxLayout(rodape)
        h.setContentsMargins(16, 0, 16, 0)
        self.rodape_base = QLabel(f"base: {self.caminho_base}")
        self.rodape_info = QLabel("")
        for wdg in (self.rodape_base, self.rodape_info):
            wdg.setObjectName("rodape_txt")
            h.addWidget(wdg)
        h.addStretch(1)
        return rodape

    def _pagina(self, titulo: str) -> tuple[QWidget, QVBoxLayout, QHBoxLayout]:
        pagina = QWidget()
        v = QVBoxLayout(pagina)
        v.setContentsMargins(22, 18, 22, 14)
        v.setSpacing(10)
        cab = QLabel(titulo)
        cab.setObjectName("titulo")
        v.addWidget(cab)
        barra = QHBoxLayout()
        barra.setSpacing(8)
        v.addLayout(barra)
        return pagina, v, barra

    def _editor(self) -> QPlainTextEdit:
        t = QPlainTextEdit()
        t.setReadOnly(True)
        t.setObjectName("editor")
        return t

    def _botao(self, rotulo: str, primario: bool = False) -> QPushButton:
        b = QPushButton(rotulo)
        b.setObjectName("primario" if primario else "secundario")
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        return b

    def _aba_log(self) -> None:
        pagina, v, barra = self._pagina("Log de Execução")
        self.omnibox = QLineEdit()
        self.omnibox.setPlaceholderText("caminho do .exe…")
        self.omnibox.returnPressed.connect(self._analisar_do_omnibox)
        barra.addWidget(self.omnibox, 1)
        b_procurar = self._botao("Procurar")
        b_procurar.clicked.connect(self._escolher_arquivo)
        barra.addWidget(b_procurar)
        self.combo_runner = QComboBox()
        self.combo_runner.addItems(detectar_runners())
        self.combo_runner.setToolTip("auto = a Tríade decide; senão força o candidato")
        barra.addWidget(self.combo_runner)
        self.chk_motor = QCheckBox("execução real")
        self.chk_motor.setToolTip("habilita a capacidade motor.ativa; desligada, nada é executado")
        self.chk_motor.toggled.connect(
            lambda ligado: capacidades.habilitar("motor.ativa", ligado))
        barra.addWidget(self.chk_motor)
        b_analisar = self._botao("Analisar", primario=True)
        b_analisar.clicked.connect(self._analisar_do_omnibox)
        barra.addWidget(b_analisar)
        self.btn_executar = self._botao("⚡ Analisar & Executar", primario=True)
        self.btn_executar.clicked.connect(self._executar_do_omnibox)
        barra.addWidget(self.btn_executar)
        self.log_prog = QLabel("nenhum programa selecionado")
        self.log_prog.setObjectName("mudo")
        barra.addWidget(self.log_prog)
        barra.addStretch(1)
        self.log_txt = self._editor()
        v.addWidget(self.log_txt, 1)
        self.pilha.addWidget(pagina)
        self._log("NWin pronto. A análise estática nunca executa o alvo.\n"
                  "Marque “execução real” para autorizar o motor; sem isso, só análise.\n", "mudo")

    def _escolher_arquivo(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Programa a analisar", "",
                                                 "Executáveis (*.exe *.dll);;Todos (*)")
        if caminho:
            self.omnibox.setText(caminho)

    def _candidatos_do_combo(self) -> list[str] | None:
        atual = self.combo_runner.currentText()
        return None if atual.startswith("auto") else [atual]

    def _analisar_do_omnibox(self) -> None:
        caminho = self.omnibox.text().strip()
        if not caminho:
            self._log("omnibox vazio: informe o caminho do .exe", "amarelo")
            return
        self._analisar_caminho(caminho)

    def _analisar_caminho(self, caminho: str) -> None:
        try:
            d = self.ciclo.analisar(caminho)
        except Exception as e:
            self._log(f"✖ falha na análise: {e}", "vermelho")
            return
        self.sha_atual = d["programa"]["sha256"]
        nome = Path(caminho).name
        self.log_prog.setText(f"{nome} · {self.sha_atual[:12]}")
        self.ia_lbl.setText(self.sha_atual[:12])
        self.led.setText("● análise pronta")
        self._log(f"✔ analisado: {nome}", "verde")
        self._log(f"  sha256: {self.sha_atual}")
        for n in d["necessidades"]:
            self._log(f"  necessidade: {n['id']} [{n['estado']}] conf={n['confianca']}")
        self._log(f"  execution_performed: {d['analise']['execution_performed']}")

    def _executar_do_omnibox(self) -> None:
        caminho = self.omnibox.text().strip()
        if not caminho or not Path(caminho).exists():
            self._log("✖ caminho inexistente no omnibox", "vermelho")
            return
        self.btn_executar.setEnabled(False)
        self.led.setText("● executando…")
        self.trabalho = TrabalhoExecucao(self.ciclo, caminho,
                                         candidatos=self._candidatos_do_combo())
        self.trabalho.linha.connect(self._log)
        self.trabalho.falhou.connect(self._execucao_falhou)
        self.trabalho.concluido.connect(self._execucao_concluida)
        self.trabalho.start()

    def _execucao_falhou(self, mensagem: str) -> None:
        self.btn_executar.setEnabled(True)
        self.led.setText("● erro")
        self._log(f"✖ {mensagem}", "vermelho")

    def _execucao_concluida(self, resultado: dict) -> None:
        self.btn_executar.setEnabled(True)
        fecho = resultado.get("fecho", {})
        desfecho = fecho.get("desfecho", "DESCONHECIDO")
        cor = {"ok": "verde", "ok-ressalvas": "amarelo"}.get(desfecho, "vermelho")
        self.led.setText(f"● ciclo fechado: {desfecho}")
        self._log(f"✔ ciclo fechado — desfecho {desfecho}; relatório em {fecho.get('relatorio', '?')}", cor)
        self._biblioteca_atualizar()
        self._relatorios_atualizar()

    def _aba_ia(self) -> None:
        pagina, v, barra = self._pagina("IA — o que a Tríade está fazendo")
        b = self._botao("Sintetizar", primario=True)
        b.clicked.connect(self._sintetizar_atual)
        barra.addWidget(b)
        self.ia_lbl = QLabel("nenhum programa selecionado")
        self.ia_lbl.setObjectName("mudo")
        barra.addWidget(self.ia_lbl)
        barra.addStretch(1)
        self.ia_txt = self._editor()
        v.addWidget(self.ia_txt, 1)
        self.pilha.addWidget(pagina)

    def _aba_agente(self) -> None:
        pagina, v, _ = self._pagina("CLI / Agente")
        self.agente_txt = self._editor()
        v.addWidget(self.agente_txt, 1)
        h = QHBoxLayout()
        h.setSpacing(8)
        self.agente_entry = QLineEdit()
        self.agente_entry.setPlaceholderText("digite um comando (ajuda)")
        self.agente_entry.returnPressed.connect(self._agente_enviar)
        h.addWidget(self.agente_entry, 1)
        b = self._botao("Enviar ▸", primario=True)
        b.clicked.connect(self._agente_enviar)
        h.addWidget(b)
        v.addLayout(h)
        self.pilha.addWidget(pagina)
        self._agente_dizer("agente", "Olá! Digite “ajuda” para ver os comandos.\n"
                                     "Eu uso exatamente os mesmos serviços da GUI e do terminal.")

    def _aba_biblioteca(self) -> None:
        pagina, v, barra = self._pagina("Biblioteca — Dicionário de Necessidades")
        b1 = self._botao("Atualizar")
        b1.clicked.connect(self._biblioteca_atualizar)
        barra.addWidget(b1)
        barra.addStretch(1)
        self.bib_tabela = QTableWidget(0, 4)
        self.bib_tabela.setObjectName("tabela")
        self.bib_tabela.setHorizontalHeaderLabels(["Programa", "Execuções", "Síntese", "Ação"])
        self.bib_tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.bib_tabela.verticalHeader().setVisible(False)
        self.bib_tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        v.addWidget(self.bib_tabela, 1)
        self.pilha.addWidget(pagina)

    def _biblioteca_atualizar(self) -> None:
        programas = sorted(self.ciclo.dicionario.base.listar_programas(),
                           key=lambda p: p["sha256"])
        self.bib_tabela.setRowCount(len(programas))
        for linha, p in enumerate(programas):
            sha = p["sha256"]
            self.bib_tabela.setItem(linha, 0, QTableWidgetItem(sha[:12]))
            self.bib_tabela.setItem(linha, 1, QTableWidgetItem(str(p.get("execucoes", 0))))
            self.bib_tabela.setItem(linha, 2, QTableWidgetItem("✔" if p.get("sintese") else "—"))
            b = self._botao("▶ Abrir")
            b.clicked.connect(lambda _=False, s=sha: self._biblioteca_abrir(s))
            self.bib_tabela.setCellWidget(linha, 3, b)

    def _biblioteca_abrir(self, sha: str) -> None:
        self.sha_atual = sha
        self.ia_lbl.setText(sha[:12])
        self.log_prog.setText(f"{sha[:12]} · da biblioteca")
        self._mostrar("ia")
        self._sintetizar_atual()

    def _aba_relatorios(self) -> None:
        pagina, v, barra = self._pagina("Relatórios — evidências imutáveis")
        b1 = self._botao("Atualizar")
        b1.clicked.connect(self._relatorios_atualizar)
        b2 = self._botao("Ver")
        b2.clicked.connect(self._relatorios_ver)
        barra.addWidget(b1)
        barra.addWidget(b2)
        barra.addStretch(1)
        self.rel_lista = QListWidget()
        self.rel_lista.setObjectName("lista")
        self.rel_lista.itemDoubleClicked.connect(lambda _i: self._relatorios_ver())
        v.addWidget(self.rel_lista, 1)
        self.pilha.addWidget(pagina)

    def _qss(self) -> str:
        t = self.t()
        return f"""
            QMainWindow, QWidget#pagina {{ background: {t['fundo']}; }}
            QFrame#lateral {{ background: {t['painel']}; border-right: 1px solid {t['borda']}; }}
            QFrame#rodape {{ background: {t['painel']}; border-top: 1px solid {t['borda']}; }}
            QLabel#rodape_txt, QLabel#mudo {{ color: {t['mudo']}; font-family: '{self._f_mono}'; font-size: 11px; }}
            QLabel#logo {{ color: {t['texto']}; font-family: '{self._f_sans}'; font-size: 22px; font-weight: 700; }}
            QLabel#lema {{ color: {t['mudo']}; font-family: '{self._f_sans}'; font-size: 11px; }}
            QLabel#titulo {{ color: {t['texto']}; font-family: '{self._f_sans}'; font-size: 17px; font-weight: 600; }}
            QLabel#led {{ color: {t['verde']}; font-family: '{self._f_mono}'; font-size: 12px; }}
            QPushButton#nav {{
                color: {t['subtexto']}; background: {t['painel']};
                border: none; border-radius: 8px; padding: 9px 12px;
                font-family: '{self._f_sans}'; font-size: 13px; text-align: left;
            }}
            QPushButton#nav:hover {{ background: {t['superficie']}; color: {t['texto']}; }}
            QPushButton#nav:checked {{ background: {t['ativo']}; color: {t['texto']}; font-weight: 600; }}
            QPushButton {{
                border: none; border-radius: 8px; padding: 9px 16px;
                font-family: '{self._f_sans}'; font-size: 13px; font-weight: 600;
            }}
            QPushButton#primario {{ background: {t['destaque']}; color: {t['fundo_botao']}; }}
            QPushButton#secundario {{ background: {t['superficie']}; color: {t['texto']}; }}
            QPushButton:hover {{ background: {t['ativo']}; }}
            QPlainTextEdit#editor, QListWidget#lista {{
                background: {t['painel']}; color: {t['texto']};
                border: 1px solid {t['borda']}; border-radius: 10px;
                font-family: '{self._f_mono}'; font-size: 13px; padding: 8px;
                selection-background-color: {t['ativo']};
            }}
            QListWidget#lista::item {{ padding: 6px 8px; }}
            QListWidget#lista::item:selected {{ background: {t['ativo']}; color: {t['texto']}; }}
            QLineEdit {{
                background: {t['painel']}; color: {t['texto']};
                border: 1px solid {t['borda']}; border-radius: 10px; padding: 10px 12px;
                font-family: '{self._f_mono}'; font-size: 13px;
            }}
            QLineEdit:focus {{ border: 1px solid {t['destaque']}; }}
            QComboBox {{
                background: {t['superficie']}; color: {t['texto']};
                border: none; border-radius: 8px; padding: 7px 10px;
                font-family: '{self._f_sans}'; font-size: 12px;
            }}
            QComboBox QAbstractItemView {{ background: {t['painel']}; color: {t['texto']}; }}
            QScrollBar:vertical {{ background: transparent; width: 10px; margin: 4px; }}
            QScrollBar::handle:vertical {{ background: {t['ativo']}; border-radius: 5px; min-height: 30px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        """

    def _aplicar_tema(self, nome: str) -> None:
        if nome in TEMAS:
            self.t_nome = nome
        t = self.t()
        app = QApplication.instance()
        if app:
            app.setFont(QFont(self._f_sans, 10))
            app.setStyleSheet(self._qss())

    def _mostrar(self, chave: str) -> None:
        ordem = ("log", "ia", "agente", "biblioteca", "relatorios")
        self.pilha.setCurrentIndex(ordem.index(chave))
        for c, b in self._nav.items():
            b.setChecked(c == chave)
        if chave == "biblioteca":
            self._biblioteca_atualizar()
        elif chave == "relatorios":
            self._relatorios_atualizar()

    def _cores(self) -> dict[str, str]:
        t = self.t()
        return {"verde": t["verde"], "vermelho": t["vermelho"], "amarelo": t["amarelo"],
                "destaque": t["destaque"], "mudo": t["mudo"], "texto": t["texto"]}

    def _log(self, texto: str, tag: str | None = None) -> None:
        c = self._cores()
        if tag and tag in c:
            self.log_txt.appendHtml(f"<span style='color:{c[tag]}'>{html.escape(texto)}</span>")
        else:
            self.log_txt.appendHtml(html.escape(texto))

    def _sintetizar_atual(self) -> None:
        if not self.sha_atual:
            QMessageBox.information(self, "NWin", "Analise um programa primeiro (aba Log).")
            return
        try:
            d = self.ciclo.sintetizar(self.sha_atual, self._candidatos_do_combo())
        except Exception as e:
            QMessageBox.critical(self, "NWin", f"falha na síntese: {e}")
            return
        self._render_ia(d)

    def _render_ia(self, d: dict) -> None:
        c = self._cores()
        dec, sim = d["decisao"], d["simulacao"]
        linhas: list[str] = []
        w = lambda txt, tag=None: linhas.append(
            f"<span style='color:{c[tag]}'>{html.escape(txt)}</span>" if tag else html.escape(txt))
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
            barra = "▓" * int(round(h["P"] / maior * 24))
            w(f"    {h['runner']:<22} {barra:<24} P={h['P']:.3f}  score={h['score']}")
        w("")
        cor_sim = "verde" if sim["veredito"] == "PASS" else ("vermelho" if sim["veredito"] == "FAIL" else "amarelo")
        w("─" * 66)
        w(f"  SIMULAÇÃO PRÉ-VOO: {sim['veredito']}", cor_sim)
        w("─" * 66)
        for a in sim["avisos"]:
            w(f"  ⚠ {a}", "amarelo")
        for cn in sim["condenacoes"]:
            w(f"  ✖ runner condenado pela memória: {cn}", "vermelho")
        for n in sim["nao_cobertos"]:
            w(f"  ◦ sem cura conhecida: {n}", "mudo")
        w("")
        w("  átomos da base N1:", "destaque")
        for a in d["sintese"]["atomos"]:
            w(f"    {a['op']:<9} {a['valor']:<14} [{a['estado']}]  ← {a['alvo']}")
        if d["sintese"]["runner"]:
            r = d["sintese"]["runner"]
            w(f"    runner     {r['escolha'] or '(abstenção)'}  [{r['estado']}]")
        self.ia_txt.setPlainText("")
        self.ia_txt.appendHtml("<br>".join(linhas))

    def _agente_dizer(self, quem: str, texto: str) -> None:
        c = self._cores()
        cor = {"voce": c["destaque"], "agente": c["texto"], "erro": c["vermelho"]}.get(quem, c["texto"])
        prefixo = {"voce": "❯ ", "agente": "◆ ", "erro": "✖ "}.get(quem, "")
        self.agente_txt.appendHtml(
            f"<span style='color:{cor}'><b>{prefixo}{html.escape(texto)}</b></span><br>")

    def _agente_enviar(self) -> None:
        texto = self.agente_entry.text().strip()
        if not texto:
            return
        self.agente_entry.clear()
        self._agente_dizer("voce", texto)
        resposta = self.agente.executar(texto)
        self._agente_dizer("erro" if resposta.startswith("erro:") else "agente", resposta)

    def _relatorios_atualizar(self) -> None:
        self.rel_lista.clear()
        for r in self.ciclo.dicionario.base.listar_relatorios():
            self.rel_lista.addItem(r.name)

    def _relatorios_ver(self) -> None:
        itens = self.rel_lista.selectedItems()
        if not itens:
            QMessageBox.information(self, "NWin", "Selecione um relatório na lista.")
            return
        caminho = self.ciclo.dicionario.base.raiz / "relatorios" / itens[0].text()
        dlg = JanelaRelatorio(self, caminho, dict(self.t(), _mono=self._f_mono))
        dlg.exec()


def main(argv: list[str] | None = None) -> int:
    app = QApplication(sys.argv[:1])
    janela = NWinQt(argv[0] if argv else None)
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
