import math
import customtkinter as ctk

def abrir_calc(janela_menu_principal):
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")

    janela = ctk.CTkToplevel(janela_menu_principal)
    janela.title("Calculadora")
    janela.geometry("800x550")
    janela.resizable(False, False)

    def voltar_para_menu():
        janela.destroy()                  
        janela_menu_principal.deiconify() 
        janela.protocol("WM_DELETE_WINDOW", voltar_para_menu)

    ctk.CTkLabel(janela, text="Calculadora", font=("Arial", 24, "bold")).pack(pady=(20, 10))

    dicas = {
        "Adição": ("Primeiro número", "Segundo número"),
        "Subtração": ("Primeiro número", "Segundo número"),
        "Multiplicação": ("Primeiro número", "Segundo número"),
        "Divisão": ("Primeiro número", "Segundo número"),
        "Raiz": ("Número da raiz (ex.: 9)", "Numero de fora da raiz"),
        "Potência": ("Base (ex.: 2)", "Expoente (ex.: 3 → 2³ = 8)"),
        "Porcentagem": ("Porcentagem (ex.: 10)", "Valor (ex.: 200 → 10% de 200 = 20)"),
    }

    operacao = ctk.CTkComboBox(janela, values=list(dicas), width=300)
    operacao.set("Adição")
    operacao.pack(pady=8)

    num1 = ctk.CTkEntry(janela, placeholder_text="Primeiro número", width=300)
    num1.pack(pady=8)

    num2 = ctk.CTkEntry(janela, placeholder_text="Segundo número", width=300)
    num2.pack(pady=8)

    def atualizar_dicas(escolha):
        p1, p2 = dicas[escolha]
        num1.configure(placeholder_text=p1)
        num2.configure(placeholder_text=p2)

    operacao.configure(command=atualizar_dicas)

    caixa = ctk.CTkFrame(janela, width=420, height=70)
    caixa.pack(pady=16)
    caixa.pack_propagate(False)

    resultado_label = ctk.CTkLabel(caixa, text="Resultado: —", font=("Arial", 18, "bold"), wraplength=390)
    resultado_label.pack(expand=True)

    def calcular():
        op = operacao.get()
        try:
            a = float(num1.get().replace(",", "."))
            if op == "Raiz":
                if a < 0:
                    resultado_label.configure(text="Erro: número negativo na raiz")
                    return
                resultado_label.configure(text=f"√{a:g} = {math.sqrt(a):g}")
                return

            b = float(num2.get().replace(",", "."))
            if op == "Divisão" and b == 0:
                resultado_label.configure(text="Erro: divisão por zero")
                return

            ops = {
                "Adição": ("+", a + b),
                "Subtração": ("-", a - b),
                "Multiplicação": ("×", a * b),
                "Divisão": ("÷", a / b),
                "Potência": ("^", math.pow(a, b)),
            }
            if op == "Porcentagem":
                resultado_label.configure(text=f"{a:g}% de {b:g} = {a * (b / 100):g}")
            else:
                simbolo, res = ops[op]
                resultado_label.configure(text=f"{a:g} {simbolo} {b:g} = {res:g}")
        except ValueError:
            resultado_label.configure(text="Digite números válidos")

    ctk.CTkButton(janela, text="Calcular", command=calcular, width=420, height=70, font=("Terminal", 18, "bold")).pack(pady=8)
    ctk.CTkButton(janela, text="Voltar ao Menu", command=voltar_para_menu, width=420, height=70, font=("Terminal", 18, "bold"), fg_color="#c0392b", hover_color="#922b21").pack(pady=8)