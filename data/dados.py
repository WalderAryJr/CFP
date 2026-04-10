# dados.py — Dados extraídos do CFP index.html
# Fonte: WAJ / WALPAR / LILI — Abril 2026

MES_ATUAL = "Abril 2026"
HOJE_DIA = 1

# ── Saldos ──────────────────────────────────────────────────────────────────
SALDOS_CC = [
    {"inst": "Cash",          "val": 0.0,       "tipo": "Conta"},
    {"inst": "btg+ WVC",      "val": 309447.65,  "tipo": "Conta"},
    {"inst": "btg+ WAJ",      "val": 5910.85,    "tipo": "Conta"},
    {"inst": "Santander WAJ", "val": 337.60,     "tipo": "Conta"},
    {"inst": "Itaú Person",   "val": 2893.96,    "tipo": "Conta"},
    {"inst": "Nubank Bank",   "val": 79.40,      "tipo": "Conta"},
    {"inst": "Bradesco",      "val": 319.21,     "tipo": "Conta"},
    {"inst": "CEF 414-3",     "val": 0.02,       "tipo": "Conta"},
    {"inst": "CEF 4555-2",    "val": 132.02,     "tipo": "Conta"},
    {"inst": "C6 R$",         "val": 100.00,     "tipo": "Conta"},
]

SALDOS_CARTAO = [
    {"inst": "AMEX 7345",        "val": 0.0,       "tipo": "Cartão"},
    {"inst": "btg+ MC",          "val": 1125.26,   "tipo": "Cartão"},
    {"inst": "C6 MC",            "val": 0.0,       "tipo": "Cartão"},
    {"inst": "Itaú Black MC",    "val": 108014.85, "tipo": "Cartão"},
    {"inst": "Itaú Latam Blk MC","val": 616612.69, "tipo": "Cartão"},
    {"inst": "Itaúcard Plat VS", "val": 4938.35,   "tipo": "Cartão"},
    {"inst": "Nubank MC",        "val": 1589.92,   "tipo": "Cartão"},
    {"inst": "Nomad R$",         "val": 0.0,       "tipo": "Cartão"},
]

SALDOS_MOEDA = [
    {"inst": "Moeda US$ Dollar", "val": 0,          "tipo": "Moeda"},
    {"inst": "Moeda € Euro",     "val": 300.0,      "tipo": "Moeda"},
    {"inst": "AVENUE US$",       "val": 866.48,     "tipo": "Moeda"},
    {"inst": "AVENUE Euro",      "val": 12.49,      "tipo": "Moeda"},
    {"inst": "C6 Euro",          "val": 20.0,       "tipo": "Moeda"},
    {"inst": "DolarApp US$",     "val": 17082.92,   "tipo": "Moeda"},
    {"inst": "Nomad US$",        "val": 2.84,       "tipo": "Moeda"},
    {"inst": "WISE EURO",        "val": 1.96,       "tipo": "Moeda"},
    {"inst": "Fundo WRF",        "val": 1510914.71, "tipo": "Fundo"},
]

TOTAL_CC     = 319220.71
TOTAL_CARTAO = 732281.07
TOTAL_MOEDA  = 1529201.40
TOTAL_GERAL  = 319220.71  # saldo disponível em contas

# ── Categorias (top 10 março 2026) ──────────────────────────────────────────
TOP_CATS = [
    {"cat": "(-) Saúde",        "val": 16799},
    {"cat": "(-) Empréstimos",  "val": 8059},
    {"cat": "(-) Parcelamentos","val": 2949},
    {"cat": "(-) Funcionários", "val": 3795},
    {"cat": "(-) Transporte",   "val": 461},
    {"cat": "(-) Presentes",    "val": 1800},
    {"cat": "(-) Seguros",      "val": 979},
    {"cat": "(-) Serviços",     "val": 152},
    {"cat": "(-) Lazer",        "val": 60},
    {"cat": "(-) Veículos",     "val": 52},
]

# ── Hoje & Vencidas ──────────────────────────────────────────────────────────
HOJE_DATA = [
    {"desc": "Alice (1ª Quinzena)",      "cat": "(-) Funcionários", "inst": "btg+ WAJ",   "nuc": "WAJ", "val": 1897.50, "status": "Pendente"},
    {"desc": "Dada - Baba contribuição", "cat": "(-) Presentes",    "inst": "btg+ WAJ",   "nuc": "WAJ", "val": 1800.00, "status": "Pendente"},
    {"desc": "Seguro Itaú AP PF 01/12",  "cat": "(-) Seguros",      "inst": "Itaú Person", "nuc": "WAJ", "val": 979.49,  "status": "Agendado"},
    {"desc": "Tarifa Pacote de Serviços","cat": "(-) Serviços",     "inst": "Santander WAJ","nuc": "WAJ", "val": 99.95,   "status": "Agendado"},
]

VENC_DATA = [
    {"desc": "Plano de Saúde (março)",           "cat": "(-) Saúde",         "inst": "Itaú Person", "nuc": "WAJ",    "venc": "10/03", "val": 12057.42},
    {"desc": "Condominio Yatcht Coast 605",       "cat": "(-) Empréstimos",   "inst": "btg+ WVC",   "nuc": "WAJ",    "venc": "05/03", "val": 484.00},
    {"desc": "Financiamento Bradesco Flat",       "cat": "(-) Parcelamentos", "inst": "Bradesco",   "nuc": "WALPAR", "venc": "10/03", "val": 2949.02},
    {"desc": "Unimed WAJ + Condominio Lili",      "cat": "(-) Saúde",         "inst": "btg+ WVC",   "nuc": "WALPAR", "venc": "05/03", "val": 4741.60},
    {"desc": "Emprestimo PANTAI - Jose Roberto",  "cat": "(-) Empréstimos",   "inst": "btg+ WAJ",   "nuc": "Outros", "venc": "06/03", "val": 2020.00},
    {"desc": "Emprestimo PANTAI - Ruanix",        "cat": "(-) Empréstimos",   "inst": "btg+ WAJ",   "nuc": "Outros", "venc": "06/03", "val": 810.00},
]

# ── Opções de filtro ─────────────────────────────────────────────────────────
INSTITUICOES = [
    "btg+ WAJ", "btg+ WVC", "Itaú Person",
    "Santander WAJ", "Bradesco", "Itaú Black MC", "Itaú Latam Blk MC"
]
NUCLEOS    = ["WAJ", "WALPAR", "LILI", "Outros"]
CATEGORIAS = [
    "(-) Seguros", "(-) Funcionários", "(-) Saúde", "(-) Veículos",
    "(-) Empréstimos", "(-) Lazer", "(-) Serviços", "(-) Doações",
    "(-) Parcelamentos", "(-) Alimentação", "(-) Residência",
    "(-) Transporte", "(-) Impostos", "(-) Presentes",
    "(-) Cuidados Pessoais", "(+) Resultados",
    "(+) Cartão Crédito", "(+) Dividas",
]
TIPOS = ["Único", "Recorrente", "Agendado", "Parcelado"]
STATUS_CONC = ["Pendente", "Reconciliado", "Transferencia"]
