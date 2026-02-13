import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import datetime

# ============================================================
# 1. Conexão com o banco de dados
# ============================================================
conexao = sqlite3.connect("pagamentos.db")
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS titulos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT,
    descricao TEXT,
    beneficiario TEXT,
    data TEXT,
    valor REAL,
    status TEXT
)
""")
conexao.commit()

# ============================================================
# 2. Função para fluxo de caixa acumulado
# ============================================================
def fluxo_caixa_timeline():
    data_inicio = entrada_data_inicio.get().strip()
    data_fim = entrada_data_fim.get().strip()

    if data_inicio == "" or data_fim == "":
        messagebox.showerror("Erro", "Informe as duas datas.")
        return

    try:
        dt_inicio = datetime.datetime.strptime(data_inicio, "%Y-%m-%d").date()
        dt_fim = datetime.datetime.strptime(data_fim, "%Y-%m-%d").date()
    except ValueError:
        messagebox.showerror("Erro", "Datas devem estar no formato AAAA-MM-DD.")
        return

    if dt_inicio > dt_fim:
        messagebox.showerror("Erro", "Data inicial não pode ser maior que a final.")
        return

    # Consulta títulos no intervalo
    cursor.execute("""
    SELECT tipo, data, valor 
    FROM titulos 
    WHERE data BETWEEN ? AND ? 
    """, (data_inicio, data_fim))
    registros = cursor.fetchall()

    # Organiza valores por dia
    dias = []
    saldo_diario = []
    saldo = 0

    dia_atual = dt_inicio
    while dia_atual <= dt_fim:
        # soma valores do dia
        total_receber = sum(r[2] for r in registros if r[0] == "a receber" and r[1] == str(dia_atual))
        total_pagar = sum(r[2] for r in registros if r[0] == "a pagar" and r[1] == str(dia_atual))

        saldo += total_receber - total_pagar
        dias.append(str(dia_atual))
        saldo_diario.append(saldo)

        dia_atual += datetime.timedelta(days=1)

    # Exibe resultado em texto
    texto_fluxo.delete("1.0", tk.END)
    texto_fluxo.insert(tk.END, "--- Evolução do Saldo ---\n")
    for d, s in zip(dias, saldo_diario):
        texto_fluxo.insert(tk.END, f"{d}: R$ {s:.2f}\n")

    # Exibe gráfico
    plt.plot(dias, saldo_diario, marker="o")
    plt.xticks(rotation=45)
    plt.title(f"Fluxo de Caixa ({data_inicio} a {data_fim})")
    plt.xlabel("Data")
    plt.ylabel("Saldo acumulado (R$)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# ============================================================
# 3. Construção da janela principal
# ============================================================
janela = tk.Tk()
janela.title("Dashboard de Fluxo de Caixa")

abas = ttk.Notebook(janela)
abas.pack(expand=True, fill="both")

# Aba Fluxo de Caixa
aba_fluxo = tk.Frame(abas)
abas.add(aba_fluxo, text="Fluxo de Caixa")

tk.Label(aba_fluxo, text="Data Início (AAAA-MM-DD):").grid(row=0, column=0)
entrada_data_inicio = tk.Entry(aba_fluxo)
entrada_data_inicio.grid(row=0, column=1)

tk.Label(aba_fluxo, text="Data Fim (AAAA-MM-DD):").grid(row=1, column=0)
entrada_data_fim = tk.Entry(aba_fluxo)
entrada_data_fim.grid(row=1, column=1)

tk.Button(aba_fluxo, text="Gerar Linha do Tempo", command=fluxo_caixa_timeline).grid(row=2, column=0, columnspan=2)

texto_fluxo = tk.Text(aba_fluxo, height=10, width=60)
texto_fluxo.grid(row=3, column=0, columnspan=2)

# ============================================================
# 4. Iniciar programa
# ============================================================
janela.mainloop()
conexao.close()
