# app.py — CFP Controle Financeiro Pessoal
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Tecnologia: Dash + Plotly  |  Python 3.10+
# Rodar: python app.py  → http://127.0.0.1:8050

import dash
from dash import dcc, html, Input, Output, State, callback_context, dash_table
import plotly.graph_objects as go
import pandas as pd

from data.dados import (
    MES_ATUAL, HOJE_DIA, TOTAL_GERAL,
    SALDOS_CC, SALDOS_CARTAO, SALDOS_MOEDA,
    TOTAL_CC, TOTAL_CARTAO, TOTAL_MOEDA,
    TOP_CATS, HOJE_DATA, VENC_DATA,
    INSTITUICOES, NUCLEOS, CATEGORIAS, TIPOS, STATUS_CONC,
)

# ── Carrega lançamentos reais do JSON ────────────────────────────────────────
import json as _json
try:
    _json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'lancamentos.json')
    with open(_json_path, 'r', encoding='utf-8') as _f:
        LANCAMENTOS = _json.load(_f)
except Exception:
    LANCAMENTOS = []

# ── Helpers ──────────────────────────────────────────────────────────────────
def fmt_brl(valor: float) -> str:
    """Formata float como R$ 1.234,56"""
    return f"R$ {abs(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def badge(status: str) -> html.Span:
    cores = {
        "Reconciliado": {"background": "#e1f5ee", "color": "#0f6e56"},
        "Pendente":     {"background": "#e6f1fb", "color": "#0c447c"},
        "Agendado":     {"background": "#faeeda", "color": "#854f0b"},
        "Transferencia":{"background": "#f3f3f0", "color": "#444"},
        "vencida":      {"background": "#fcebeb", "color": "#a32d2d"},
    }
    estilo = cores.get(status, {"background": "#e6f1fb", "color": "#0c447c"})
    return html.Span(
        status,
        style={
            "display": "inline-block", "padding": "2px 8px",
            "borderRadius": "20px", "fontSize": "11px", "fontWeight": "500",
            **estilo
        }
    )

# ── App ───────────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    title="CFP — Controle Financeiro Pessoal",
    suppress_callback_exceptions=True,
)

# ── Estilos globais ───────────────────────────────────────────────────────────
CORES = {
    "verde":    "#1a6b4a",
    "verde_cl": "#e1f5ee",
    "vermelho": "#c0392b",
    "verm_cl":  "#fcebeb",
    "laranja":  "#e67e22",
    "laran_cl": "#faeeda",
    "cinza":    "#73726c",
    "bg":       "#f8f8f6",
    "surface":  "#ffffff",
    "surf2":    "#f3f3f0",
    "text":     "#1a1a18",
    "text2":    "#6b6b66",
    "text3":    "#9a9a94",
    "border":   "rgba(0,0,0,0.08)",
}

ESTILO_CARD = {
    "background": CORES["surface"],
    "border": f"0.5px solid {CORES['border']}",
    "borderRadius": "14px",
    "overflow": "hidden",
    "marginBottom": "16px",
}

ESTILO_MET = {
    "background": CORES["surf2"],
    "borderRadius": "10px",
    "padding": "13px 15px",
    "flex": "1",
    "minWidth": "140px",
}

def met_card(label, valor_id, sub, cor=None):
    estilo = {**ESTILO_MET}
    return html.Div([
        html.Div(label, style={"fontSize": "11px", "color": CORES["text2"],
                               "textTransform": "uppercase", "letterSpacing": "0.5px",
                               "marginBottom": "5px"}),
        html.Div(id=valor_id, style={"fontSize": "20px", "fontWeight": "600",
                                     "letterSpacing": "-0.5px",
                                     "color": cor or CORES["text"]}),
        html.Div(sub, style={"fontSize": "11px", "color": CORES["text3"], "marginTop": "2px"}),
    ], style=estilo)

def card(titulo, conteudo, subtitulo=None):
    return html.Div([
        html.Div([
            html.H3(titulo, style={"fontSize": "13px", "fontWeight": "500"}),
            html.Span(subtitulo or "", style={"fontSize": "11px", "color": CORES["text3"]}),
        ], style={"padding": "12px 16px", "borderBottom": f"0.5px solid {CORES['border']}",
                  "display": "flex", "alignItems": "center", "justifyContent": "space-between"}),
        conteudo,
    ], style=ESTILO_CARD)

# ── Layout ─────────────────────────────────────────────────────────────────────
app.layout = html.Div([

    # Header
    html.Div([
        html.Div([
            html.H1([
                html.Span(style={"display": "inline-block", "width": "8px", "height": "8px",
                                 "background": CORES["verde"], "borderRadius": "50%",
                                 "marginRight": "8px", "verticalAlign": "middle"}),
                "CFP — Controle Financeiro Pessoal"
            ], style={"fontSize": "17px", "fontWeight": "600", "letterSpacing": "-0.3px"}),
            html.Div(f"{MES_ATUAL} · WAJ / WALPAR / LILI",
                     style={"fontSize": "11px", "color": CORES["text2"], "marginTop": "2px"}),
        ]),
        html.Div("v2.0", style={"fontSize": "12px", "color": CORES["text3"]}),
    ], style={"display": "flex", "alignItems": "center", "justifyContent": "space-between",
              "padding": "18px 0 14px", "borderBottom": f"0.5px solid {CORES['border']}",
              "marginBottom": "20px"}),

    # Navegação por abas
    dcc.Tabs(
        id="tabs",
        value="dashboard",
        children=[
            dcc.Tab(label="Dashboard",        value="dashboard"),
            dcc.Tab(label="Hoje & Vencidas",  value="hoje"),
            dcc.Tab(label="Lançamentos",      value="lancamentos"),
            dcc.Tab(label="+ Novo",           value="novo"),
            dcc.Tab(label="Conciliação",      value="conciliacao"),
            dcc.Tab(label="Importar Extrato", value="extrato"),
        ],
        style={"marginBottom": "20px"},
        colors={"border": CORES["border"], "primary": CORES["verde"], "background": CORES["bg"]},
    ),

    # Conteúdo dinâmico por aba
    html.Div(id="tab-content"),

    # Store para lançamentos adicionados em sessão
    dcc.Store(id="store-lancamentos", data=LANCAMENTOS),

], style={"maxWidth": "980px", "margin": "0 auto", "padding": "0 16px 40px",
          "fontFamily": "'Segoe UI', system-ui, sans-serif", "fontSize": "13px",
          "background": CORES["bg"], "minHeight": "100vh", "color": CORES["text"]})


# ── Callback principal: troca de abas ─────────────────────────────────────────
@app.callback(
    Output("tab-content", "children"),
    Input("tabs", "value"),
    State("store-lancamentos", "data"),
)
def render_tab(tab, lancamentos):
    if tab == "dashboard":
        return layout_dashboard()
    elif tab == "hoje":
        return layout_hoje()
    elif tab == "lancamentos":
        return layout_lancamentos(lancamentos or [])
    elif tab == "novo":
        return layout_novo()
    elif tab == "conciliacao":
        return layout_conciliacao(lancamentos or [])
    elif tab == "extrato":
        return layout_extrato()
    return html.Div("Aba não encontrada.")


# ── ABA: DASHBOARD ────────────────────────────────────────────────────────────
def layout_dashboard():
    # Métricas
    df = pd.DataFrame(LANCAMENTOS) if LANCAMENTOS else pd.DataFrame(
        columns=["desc","cat","inst","nuc","venc","deb","cred","tipo","conc","mes"])

    total_cred = df["cred"].sum() if not df.empty else 0
    total_deb  = df["deb"].sum()  if not df.empty else 0
    total_lanc = len(df)

    # Barras de categorias
    max_val = TOP_CATS[0]["val"] if TOP_CATS else 1
    barras = html.Div([
        html.Div([
            html.Div(d["cat"], style={"width": "160px", "fontSize": "12px",
                                      "color": CORES["text2"], "flexShrink": "0",
                                      "whiteSpace": "nowrap", "overflow": "hidden",
                                      "textOverflow": "ellipsis"}),
            html.Div(html.Div(style={
                "height": "100%", "borderRadius": "4px", "background": CORES["verde"],
                "width": f"{round(d['val']/max_val*100)}%"
            }), style={"flex": "1", "height": "8px", "background": CORES["surf2"],
                       "borderRadius": "4px", "overflow": "hidden"}),
            html.Div(fmt_brl(d["val"]), style={"width": "90px", "textAlign": "right",
                                               "fontSize": "12px", "fontWeight": "500",
                                               "color": CORES["vermelho"], "flexShrink": "0"}),
            html.Div(f"{round(d['val']/max_val*100)}%",
                     style={"width": "36px", "textAlign": "right", "fontSize": "11px",
                            "color": CORES["text3"], "flexShrink": "0"}),
        ], style={"display": "flex", "alignItems": "center", "gap": "8px",
                  "padding": "6px 0", "borderBottom": f"0.5px solid {CORES['border']}"})
        for d in TOP_CATS
    ], style={"padding": "12px 16px"})

    # Gráfico Débitos vs Créditos
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Débitos",
        x=["Jan/24","Fev/24","Mar/24","Abr/24","Mai/24","Jun/24",
           "Jul/24","Ago/24","Set/24","Out/24","Nov/24","Dez/24",
           "Jan/25","Fev/25","Mar/25","Abr/25","Mai/25","Jun/25",
           "Jul/25","Ago/25","Set/25","Out/25","Nov/25","Dez/25",
           "Jan/26","Fev/26","Mar/26"],
        y=[45000,38000,52000,41000,55000,43000,48000,39000,61000,44000,57000,72000,
           46000,41000,58000,43000,62000,45000,51000,38000,64000,47000,59000,68000,
           42000,37000,35094],
        marker_color="rgba(192,57,43,0.7)", marker_line_width=0,
    ))
    fig.add_trace(go.Bar(
        name="Créditos",
        x=["Jan/24","Fev/24","Mar/24","Abr/24","Mai/24","Jun/24",
           "Jul/24","Ago/24","Set/24","Out/24","Nov/24","Dez/24",
           "Jan/25","Fev/25","Mar/25","Abr/25","Mai/25","Jun/25",
           "Jul/25","Ago/25","Set/25","Out/25","Nov/25","Dez/25",
           "Jan/26","Fev/26","Mar/26"],
        y=[38000,42000,35000,48000,32000,51000,44000,46000,39000,55000,41000,63000,
           42000,47000,38000,52000,35000,57000,43000,49000,37000,58000,44000,61000,
           39000,44000,30000],
        marker_color="rgba(26,107,74,0.7)", marker_line_width=0,
    ))
    fig.update_layout(
        barmode="group", height=190, margin=dict(l=40, r=10, t=10, b=40),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=1.1, font=dict(size=11)),
        font=dict(family="Segoe UI, system-ui, sans-serif", size=10),
        yaxis=dict(tickformat=",.0f", tickprefix="R$", gridcolor="rgba(128,128,128,0.1)"),
        xaxis=dict(showgrid=False),
    )

    # Saldos por instituição
    saldo_rows = html.Div([
        html.Div([
            html.Span(s["inst"], style={"fontSize": "12px"}),
            html.Span(fmt_brl(s["val"]), style={"fontSize": "12px", "fontWeight": "500",
                                                  "color": CORES["verde"] if s["val"] > 0 else CORES["text3"]}),
        ], style={"display": "flex", "justifyContent": "space-between", "alignItems": "center",
                  "padding": "5px 0", "borderBottom": f"0.5px solid {CORES['border']}"})
        for s in SALDOS_CC if s["val"] > 0
    ])

    return html.Div([
        # Métricas
        html.Div([
            html.Div([
                html.Div("Saldo contas", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(fmt_brl(TOTAL_GERAL), style={"fontSize":"20px","fontWeight":"600",
                         "color":CORES["verde"]}),
                html.Div("Total em conta", style={"fontSize":"11px","color":CORES["text3"],"marginTop":"2px"}),
            ], style=ESTILO_MET),
            html.Div([
                html.Div("Receitas", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(fmt_brl(total_cred), style={"fontSize":"20px","fontWeight":"600"}),
                html.Div("Jan–Abr 2026", style={"fontSize":"11px","color":CORES["text3"],"marginTop":"2px"}),
            ], style=ESTILO_MET),
            html.Div([
                html.Div("Despesas", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(fmt_brl(total_deb), style={"fontSize":"20px","fontWeight":"600",
                         "color":CORES["vermelho"]}),
                html.Div("Jan–Abr 2026", style={"fontSize":"11px","color":CORES["text3"],"marginTop":"2px"}),
            ], style=ESTILO_MET),
            html.Div([
                html.Div("Lançamentos", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(str(total_lanc), style={"fontSize":"20px","fontWeight":"600"}),
                html.Div("No período", style={"fontSize":"11px","color":CORES["text3"],"marginTop":"2px"}),
            ], style=ESTILO_MET),
        ], style={"display":"flex","gap":"10px","marginBottom":"18px","flexWrap":"wrap"}),

        # Summary grid
        html.Div([
            html.Div([
                html.H4("Saldos finais — Março 2026",
                        style={"fontSize":"11px","textTransform":"uppercase","letterSpacing":"0.5px",
                               "color":CORES["text2"],"marginBottom":"10px"}),
                saldo_rows,
            ], style={"background":CORES["surf2"],"borderRadius":"10px","padding":"14px","flex":"1"}),
            html.Div([
                html.H4("Conciliação do mês",
                        style={"fontSize":"11px","textTransform":"uppercase","letterSpacing":"0.5px",
                               "color":CORES["text2"],"marginBottom":"10px"}),
                html.Div("78% reconciliado", style={"fontSize":"20px","fontWeight":"600",
                                                    "color":CORES["verde"],"marginBottom":"8px"}),
                html.Div(style={"width":"100%","borderRadius":"4px","height":"6px",
                                "background":CORES["surf2"],"overflow":"hidden"},
                         children=html.Div(style={"height":"100%","borderRadius":"4px",
                                                   "width":"78%","background":CORES["verde"]})),
            ], style={"background":CORES["surf2"],"borderRadius":"10px","padding":"14px","flex":"1"}),
        ], style={"display":"flex","gap":"12px","marginBottom":"16px","flexWrap":"wrap"}),

        # Barras categorias
        card("Despesas por categoria — março 2026", barras, "Top 10"),

        # Gráfico
        card("Débitos vs Créditos — 2024 a 2026",
             html.Div(dcc.Graph(figure=fig, config={"displayModeBar": False}),
                      style={"padding": "12px 16px"})),
    ])


# ── ABA: HOJE & VENCIDAS ──────────────────────────────────────────────────────
def layout_hoje():
    total_hoje = sum(d["val"] for d in HOJE_DATA)
    total_venc = sum(d["val"] for d in VENC_DATA)

    def row_hoje(d):
        return html.Tr([
            html.Td(f"dia {d.get('venc', HOJE_DIA)}", style={"fontSize":"12px","color":CORES["laranja"],"whiteSpace":"nowrap"}),
            html.Td(d["desc"]),
            html.Td(fmt_brl(d["val"]), style={"textAlign":"right","color":CORES["vermelho"],"fontWeight":"500"}),
            html.Td(badge(d["status"])),
            html.Td(html.Span(d["inst"], style={"background":CORES["surf2"],"padding":"2px 7px",
                                                 "borderRadius":"6px","fontSize":"11px"})),
            html.Td(html.Span(d["nuc"], style={"padding":"1px 6px","background":CORES["surf2"],
                                               "borderRadius":"4px","fontSize":"10px","color":CORES["text3"]})),
            html.Td(d["cat"], style={"fontSize":"12px","color":CORES["text2"]}),
        ])

    def row_venc(d):
        return html.Tr([
            html.Td(d["venc"], style={"fontSize":"12px","color":CORES["vermelho"],"whiteSpace":"nowrap"}),
            html.Td(d["desc"]),
            html.Td(fmt_brl(d["val"]), style={"textAlign":"right","color":CORES["vermelho"],"fontWeight":"500"}),
            html.Td(badge("Pendente")),
            html.Td(html.Span(d["inst"], style={"background":CORES["surf2"],"padding":"2px 7px",
                                                 "borderRadius":"6px","fontSize":"11px"})),
            html.Td(html.Span(d["nuc"], style={"padding":"1px 6px","background":CORES["surf2"],
                                               "borderRadius":"4px","fontSize":"10px","color":CORES["text3"]})),
            html.Td(d["cat"], style={"fontSize":"12px","color":CORES["text2"]}),
        ])

    cols_hoje = html.Thead(html.Tr([
        html.Th("Dia"), html.Th("Descrição"), html.Th("Débito"), html.Th("Conciliação"),
        html.Th("Instituição"), html.Th("Núcleo"), html.Th("Categoria"),
    ]))

    return html.Div([
        html.Div([
            html.Div([
                html.Div("Vence hoje", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(fmt_brl(total_hoje), style={"fontSize":"20px","fontWeight":"600","color":CORES["laranja"]}),
                html.Div(f"{len(HOJE_DATA)} lançamentos — {HOJE_DIA} abr", style={"fontSize":"11px","color":CORES["text3"]}),
            ], style=ESTILO_MET),
            html.Div([
                html.Div("Pendentes abril", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div(fmt_brl(total_venc), style={"fontSize":"20px","fontWeight":"600","color":CORES["vermelho"]}),
                html.Div(f"{len(VENC_DATA)} lançamentos", style={"fontSize":"11px","color":CORES["text3"]}),
            ], style=ESTILO_MET),
            html.Div([
                html.Div("Créditos previstos", style={"fontSize":"11px","color":CORES["text2"],
                         "textTransform":"uppercase","letterSpacing":"0.5px","marginBottom":"5px"}),
                html.Div("R$ 155.385", style={"fontSize":"20px","fontWeight":"600","color":CORES["verde"]}),
                html.Div("Entradas de abril", style={"fontSize":"11px","color":CORES["text3"]}),
            ], style=ESTILO_MET),
        ], style={"display":"flex","gap":"10px","marginBottom":"18px","flexWrap":"wrap"}),

        html.Div("Vence hoje", style={"fontSize":"11px","fontWeight":"500","textTransform":"uppercase",
                                       "letterSpacing":"0.5px","color":CORES["text2"],"marginBottom":"10px"}),
        html.Div(html.Table([cols_hoje, html.Tbody([row_hoje(d) for d in HOJE_DATA])],
                            style={"width":"100%","borderCollapse":"collapse"}),
                 style={"overflowX":"auto"}),

        html.Br(),
        html.Div("Pendentes — abril 2026", style={"fontSize":"11px","fontWeight":"500",
                  "textTransform":"uppercase","letterSpacing":"0.5px","color":CORES["text2"],"marginBottom":"10px"}),
        html.Div(html.Table([cols_hoje, html.Tbody([row_venc(d) for d in VENC_DATA])],
                            style={"width":"100%","borderCollapse":"collapse"}),
                 style={"overflowX":"auto"}),
    ])


# ── ABA: LANÇAMENTOS ───────────────────────────────────────────────────────────
def layout_lancamentos(lancamentos):
    opcoes_inst = [{"label": "Todas instituições", "value": ""}] + \
                  [{"label": i, "value": i} for i in INSTITUICOES]
    opcoes_nuc  = [{"label": "Todos núcleos", "value": ""}] + \
                  [{"label": n, "value": n} for n in NUCLEOS]
    opcoes_conc = [{"label": "Todos status", "value": ""},
                   {"label": "Reconciliado", "value": "Reconciliado"},
                   {"label": "Pendente",     "value": "Pendente"}]

    return html.Div([
        html.Div([
            dcc.Input(id="f-busca", type="text", placeholder="Buscar...",
                      debounce=True, style={"flex":"1","minWidth":"140px","padding":"7px 10px",
                                             "borderRadius":"8px","border":f"0.5px solid {CORES['border']}",
                                             "fontSize":"13px","fontFamily":"Segoe UI, system-ui, sans-serif"}),
            dcc.Dropdown(id="f-inst",  options=opcoes_inst, value="", clearable=False,
                         style={"minWidth":"180px"}),
            dcc.Dropdown(id="f-nuc",   options=opcoes_nuc,  value="", clearable=False,
                         style={"minWidth":"120px"}),
            dcc.Dropdown(id="f-conc",  options=opcoes_conc, value="", clearable=False,
                         style={"minWidth":"140px"}),
        ], style={"display":"flex","gap":"8px","alignItems":"center","marginBottom":"12px","flexWrap":"wrap"}),

        html.Div(id="tabela-lancamentos"),
    ])


@app.callback(
    Output("tabela-lancamentos", "children"),
    Input("f-busca", "value"),
    Input("f-inst",  "value"),
    Input("f-nuc",   "value"),
    Input("f-conc",  "value"),
    State("store-lancamentos", "data"),
)
def filtrar_lancamentos(busca, inst, nuc, conc, lancamentos):
    dados = lancamentos or []
    if busca:
        busca = busca.lower()
        dados = [d for d in dados if busca in (d.get("desc","") + d.get("cat","") + d.get("inst","")).lower()]
    if inst:
        dados = [d for d in dados if d.get("inst") == inst]
    if nuc:
        dados = [d for d in dados if d.get("nuc") == nuc]
    if conc:
        dados = [d for d in dados if d.get("conc") == conc]

    if not dados:
        return html.Div("Nenhum resultado.", style={"textAlign":"center","padding":"28px","color":CORES["text3"]})

    total_deb  = sum(d.get("deb", 0)  for d in dados)
    total_cred = sum(d.get("cred", 0) for d in dados)

    th_style = {"fontSize":"11px","fontWeight":"500","color":CORES["text2"],
                "textTransform":"uppercase","letterSpacing":"0.3px","padding":"9px 14px",
                "borderBottom":f"0.5px solid {CORES['border']}","textAlign":"left",
                "background":CORES["surf2"]}
    td_style = {"padding":"9px 14px","borderBottom":f"0.5px solid {CORES['border']}",
                "verticalAlign":"middle"}

    cabecalho = html.Thead(html.Tr([
        html.Th("Dia",         style=th_style),
        html.Th("Descrição",   style=th_style),
        html.Th("Débito",      style={**th_style,"textAlign":"right"}),
        html.Th("Crédito",     style={**th_style,"textAlign":"right"}),
        html.Th("Conciliação", style=th_style),
        html.Th("Instituição", style=th_style),
        html.Th("Núcleo",      style=th_style),
        html.Th("Categoria",   style=th_style),
        html.Th("Tipo",        style=th_style),
    ]))

    linhas = [html.Tr([
        html.Td(f"dia {d.get('venc','—')}", style={**td_style,"fontSize":"12px","color":CORES["text3"],"whiteSpace":"nowrap"}),
        html.Td(d.get("desc",""),            style=td_style),
        html.Td(fmt_brl(d["deb"])  if d.get("deb")  else "—", style={**td_style,"textAlign":"right","color":CORES["vermelho"],"fontWeight":"500"}),
        html.Td(fmt_brl(d["cred"]) if d.get("cred") else "—", style={**td_style,"textAlign":"right","color":CORES["verde"],"fontWeight":"500"}),
        html.Td(badge(d.get("conc","Pendente")), style=td_style),
        html.Td(html.Span(d.get("inst",""), style={"background":CORES["surf2"],"padding":"2px 7px","borderRadius":"6px","fontSize":"11px"}), style=td_style),
        html.Td(html.Span(d.get("nuc",""),  style={"padding":"1px 6px","background":CORES["surf2"],"borderRadius":"4px","fontSize":"10px","color":CORES["text3"]}), style=td_style),
        html.Td(d.get("cat",""),  style={**td_style,"fontSize":"12px","color":CORES["text2"]}),
        html.Td(d.get("tipo",""), style={**td_style,"fontSize":"11px","color":CORES["text3"]}),
    ]) for d in dados]

    rodape = html.Tfoot(html.Tr([
        html.Td(f"Total ({len(dados)} itens)", colSpan=2, style={**td_style,"fontWeight":"600","background":CORES["surf2"]}),
        html.Td(fmt_brl(total_deb),  style={**td_style,"textAlign":"right","fontWeight":"600","background":CORES["surf2"],"color":CORES["vermelho"]}),
        html.Td(fmt_brl(total_cred), style={**td_style,"textAlign":"right","fontWeight":"600","background":CORES["surf2"],"color":CORES["verde"]}),
        html.Td("", colSpan=5, style={**td_style,"background":CORES["surf2"]}),
    ]))

    return html.Div(
        html.Table([cabecalho, html.Tbody(linhas), rodape],
                   style={"width":"100%","borderCollapse":"collapse"}),
        style={"overflowX":"auto","border":f"0.5px solid {CORES['border']}",
               "borderRadius":"14px","overflow":"hidden"}
    )


# ── ABA: NOVO LANÇAMENTO ──────────────────────────────────────────────────────
def layout_novo():
    inp = lambda id_, ph, **kw: dcc.Input(
        id=id_, placeholder=ph, type="text", debounce=True,
        style={"padding":"7px 10px","borderRadius":"8px","border":f"0.5px solid {CORES['border']}",
               "fontSize":"13px","fontFamily":"Segoe UI, system-ui, sans-serif",
               "width":"100%"}, **kw)
    sel = lambda id_, opts: dcc.Dropdown(id=id_, options=[{"label":o,"value":o} for o in opts],
                                          clearable=False, style={"fontSize":"13px"})
    lbl = lambda txt: html.Label(txt, style={"fontSize":"11px","color":CORES["text2"],
                                             "textTransform":"uppercase","letterSpacing":"0.4px"})
    fld = lambda label, comp: html.Div([lbl(label), comp],
                                        style={"display":"flex","flexDirection":"column","gap":"4px"})

    return html.Div([
        html.Div([
            html.Div([
                html.H3("Novo lançamento", style={"fontSize":"13px","fontWeight":"500"}),
            ], style={"padding":"12px 16px","borderBottom":f"0.5px solid {CORES['border']}"}),

            html.Div([
                fld("Descrição", inp("n-desc", "Ex: Netflix, Seguro, Aluguel...")),
                html.Br(),
                html.Div([
                    fld("Débito (R$)",     inp("n-deb",  "0,00", type="number")),
                    fld("Crédito (R$)",    inp("n-cred", "0,00", type="number")),
                    fld("Dia vencimento",  inp("n-venc", "1-31", type="number")),
                ], style={"display":"grid","gridTemplateColumns":"1fr 1fr 1fr","gap":"10px","marginBottom":"10px"}),
                html.Div([
                    fld("Categoria",   sel("n-cat",  CATEGORIAS)),
                    fld("Instituição", sel("n-inst", INSTITUICOES)),
                    fld("Núcleo",      sel("n-nuc",  NUCLEOS)),
                    fld("Tipo",        sel("n-tipo", TIPOS)),
                    fld("Conciliação", sel("n-conc", STATUS_CONC)),
                ], style={"display":"grid","gridTemplateColumns":"1fr 1fr","gap":"10px","marginBottom":"10px"}),

                html.Div([
                    html.Button("Limpar",            id="btn-limpar", n_clicks=0,
                                style={"padding":"6px 12px","borderRadius":"8px","border":f"0.5px solid {CORES['border']}",
                                       "background":"none","cursor":"pointer","fontSize":"12px"}),
                    html.Button("Salvar lançamento", id="btn-salvar", n_clicks=0,
                                style={"padding":"6px 12px","borderRadius":"8px","border":"none",
                                       "background":CORES["verde"],"color":"#fff","cursor":"pointer","fontSize":"12px"}),
                ], style={"display":"flex","gap":"8px","justifyContent":"flex-end","marginTop":"16px"}),

                html.Div(id="msg-salvo", style={"marginTop":"10px"}),
            ], style={"padding":"16px"}),
        ], style={**ESTILO_CARD, "maxWidth":"700px"}),
    ])


@app.callback(
    Output("store-lancamentos", "data"),
    Output("msg-salvo", "children"),
    Input("btn-salvar", "n_clicks"),
    State("n-desc",  "value"),
    State("n-deb",   "value"),
    State("n-cred",  "value"),
    State("n-venc",  "value"),
    State("n-cat",   "value"),
    State("n-inst",  "value"),
    State("n-nuc",   "value"),
    State("n-tipo",  "value"),
    State("n-conc",  "value"),
    State("store-lancamentos", "data"),
    prevent_initial_call=True,
)
def salvar_lancamento(n, desc, deb, cred, venc, cat, inst, nuc, tipo, conc, dados_atuais):
    if not desc:
        return dados_atuais, html.Div("⚠ Informe a descrição.", style={"color": CORES["vermelho"]})
    novo = {
        "desc": desc, "deb": float(deb or 0), "cred": float(cred or 0),
        "venc": int(venc or 1), "cat": cat or "", "inst": inst or "",
        "nuc": nuc or "", "tipo": tipo or "Único", "conc": conc or "Pendente",
    }
    dados = (dados_atuais or []) + [novo]
    msg = html.Div("✓ Lançamento salvo com sucesso!",
                   style={"background": CORES["verde_cl"], "borderRadius": "8px",
                          "padding": "10px", "color": "#0f6e56", "fontSize": "13px",
                          "textAlign": "center"})
    return dados, msg


# ── ABA: CONCILIAÇÃO ──────────────────────────────────────────────────────────
def layout_conciliacao(lancamentos):
    pendentes = [d for d in (lancamentos or []) if d.get("conc") == "Pendente"]
    return html.Div([
        html.Div(f"{len(pendentes)} lançamentos pendentes de conciliação.",
                 style={"padding":"16px","color":CORES["text2"],"fontSize":"13px"}),
        html.Div("Em construção — Parte 3 do desenvolvimento.",
                 style={"padding":"16px","color":CORES["text3"],"fontSize":"12px"}),
    ], style=ESTILO_CARD)


# ── ABA: IMPORTAR EXTRATO ─────────────────────────────────────────────────────
def layout_extrato():
    return html.Div([
        html.Div("Importar Extrato — Em construção.",
                 style={"padding":"28px","textAlign":"center","color":CORES["text3"]}),
    ], style=ESTILO_CARD)


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050)
server = app.server  # necessário para o Render/gunicorn

