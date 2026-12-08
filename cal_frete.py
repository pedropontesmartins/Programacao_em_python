import customtkinter as ctk
import os
import tempfile

AEROPORTOS = {
    "Congonhas-SP (102 km)": ("Congonhas-SP", 102),
    "Guarulhos-SP (112 km)": ("Guarulhos-SP", 112),
    "Campo de Marte-SP (98 km)": ("Campo de Marte-SP", 98),
    "Pinto Martins-CE (2922 km)": ("Pinto Martins-CE", 2922),
    "Eduardo Gomes-AM (6294 km)": ("Eduardo Gomes-AM", 6294),
}

def abrir_cotacao(janela_menu_principal):
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("green")
    

    janela = ctk.CTkToplevel(janela_menu_principal)
    janela.title("Cotação de Frete")
    janela.geometry("800x700")
    janela.resizable(False, False)

    def voltar_para_menu():
        janela.destroy()
        janela_menu_principal.deiconify()
        janela.protocol("WM_DELETE_WINDOW", voltar_para_menu)

    ctk.CTkLabel(
        janela,
        text="COTAÇÃO DE FRETE (Viracopos)",
        font=("Terminal", 20, "bold"),
    ).pack(pady=(15, 8))

    f_inputs = ctk.CTkFrame(janela)
    f_inputs.pack(fill="x", padx=70, pady=8)
    f_inputs.grid_columnconfigure((0, 1, 2), weight=1)

    ctk.CTkLabel(f_inputs, text="Destino", font=("Terminal", 12, "bold")).grid(
        row=0, column=0, sticky="w", padx=10, pady=(10, 2)
    )
    ctk.CTkLabel(f_inputs, text="Embalagem", font=("Terminal", 12, "bold")).grid(
        row=0, column=1, sticky="w", padx=10, pady=(10, 2)
    )
    combo_dest = ctk.CTkComboBox(f_inputs, values=list(AEROPORTOS.keys()), height=35)
    combo_dest.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
    combo_dest.set("Selecione um destino...")

    combo_emb = ctk.CTkComboBox(
        f_inputs,
        values=["[1] Caixa (m)", "[2] Container (cm)"],
        height=35,
    )
    combo_emb.grid(row=1, column=1, padx=10, pady=(0, 10), sticky="ew")
    combo_emb.set("Selecione a embalagem...")

    ctk.CTkLabel(
        f_inputs, text="Dimensões (altura, largura e profundidade)",
        font=("Terminal", 12, "bold"),
    ).grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=(5, 2))
    e_y = ctk.CTkEntry(f_inputs, placeholder_text="Altura", height=35)
    e_y.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
    e_x = ctk.CTkEntry(f_inputs, placeholder_text="Largura", height=35)
    e_x.grid(row=3, column=1, padx=10, pady=(0, 10), sticky="ew")
    e_z = ctk.CTkEntry(f_inputs, placeholder_text="Profundidade", height=35)
    e_z.grid(row=3, column=2, padx=10, pady=(0, 10), sticky="ew")

    ctk.CTkLabel(f_inputs, text="Carga", font=("Terminal", 12, "bold")).grid(
        row=4, column=0, columnspan=2, sticky="w", padx=10, pady=(2, 2)
    )
    e_w = ctk.CTkEntry(f_inputs, placeholder_text="Peso por item (kg)", height=35)
    e_w.grid(row=5, column=0, padx=10, pady=(0, 12), sticky="ew")
    e_itens = ctk.CTkEntry(f_inputs, placeholder_text="Quantidade de itens", height=35)
    e_itens.grid(row=5, column=1, padx=10, pady=(0, 12), sticky="ew")

    res_lbl = ctk.CTkLabel(janela, text="Resultado: —", font=("Terminal", 14, "bold"))
    res_lbl.pack(pady=(5, 2))

    f_resumo = ctk.CTkFrame(janela)
    f_resumo.pack(fill="x", padx=100, pady=5)
    ctk.CTkLabel(f_resumo, text="Resumo da cotação", font=("Terminal", 12, "bold")).pack(
        anchor="w", padx=12, pady=(8, 0)
    )
    caixa_resumo = ctk.CTkTextbox(f_resumo, height=105, font=("Consolas", 13))
    caixa_resumo.pack(fill="x", padx=10, pady=(4, 10))
    caixa_resumo.insert("end", "Seu resumo aparecerá aqui!")
    caixa_resumo.configure(state="disabled")

    def obter_resumo():
        return caixa_resumo.get("1.0", "end").strip()

    def copiar_resumo():
        resumo = obter_resumo()
        if not resumo or resumo == "Seu resumo aparecerá aqui!":
            res_lbl.configure(text="Erro: calcule o frete antes de copiar.")
            return

        janela.clipboard_clear()
        janela.clipboard_append(resumo)
        res_lbl.configure(text="Resumo copiado para a área de transferência.")

    def imprimir_resumo():
        resumo = obter_resumo()
        if not resumo or resumo == "Seu resumo aparecerá aqui!":
            res_lbl.configure(text="Erro: calcule o frete antes de imprimir.")
            return

        arquivo = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".txt",
            prefix="cotacao_frete_",
            delete=False,
        )
        try:
            arquivo.write(resumo)
            arquivo.close()
            os.startfile(arquivo.name, "print")
            res_lbl.configure(text="Resumo enviado para impressão.")
        except Exception as erro:
            arquivo.close()
            res_lbl.configure(text=f"Erro ao imprimir: {erro}")

    def calcular_frete():
        try:
            sel_dest = combo_dest.get()
            sel_emb = combo_emb.get()

            if sel_dest not in AEROPORTOS or not sel_emb.startswith("["):
                res_lbl.configure(text="Erro: Selecione o destino e a embalagem nas listas.")
                return
            
            nome, dist = AEROPORTOS[sel_dest]
            emb = "1" if "[1]" in sel_emb else "2"

            y = float(e_y.get().replace(",", "."))
            x = float(e_x.get().replace(",", "."))
            z = float(e_z.get().replace(",", "."))
            w = float(e_w.get().replace(",", "."))
            itens = int(e_itens.get().strip())

            f = 0.015 if emb == "1" else 0.026
            if emb == "2": 
                y, x, z = y / 100, x / 100, z / 100

            volume = y * x* z
            cubagem = y * x * z * 166.67
            peso_real = max(cubagem, w)
            total = peso_real * dist * f * itens
            
            res_lbl.configure(text=f"Destino: {nome} ({dist} KM) | Total: R$ {total:,.2f}")
        except ValueError:
            res_lbl.configure(text="Erro: Preencha todos os campos numéricos corretamente.")
            return

        resumo = (
            f"Origem:           Viracopos (Campinas-SP)\n"
            f"Destino:          {nome} ({dist} km)\n"
            f"Volume:           {volume:.4f} m³\n"
            f"Peso Real:        {peso_real:.2f} kg | Cubado: {cubagem:.2f} kg\n"
            f"Custo do Frete:   R$ {total:.2f}"
        )
        caixa_resumo.configure(state="normal")
        caixa_resumo.delete("1.0", "end")
        caixa_resumo.insert("end", resumo)
        caixa_resumo.configure(state="disabled")
 
    ctk.CTkButton(janela, text="Calcular Cotação", command=calcular_frete, width=560, height=40, font=("Terminal", 15, "bold")).pack(pady=5)
    botoes_resumo = ctk.CTkFrame(janela, fg_color="transparent")
    botoes_resumo.pack(pady=5)
    ctk.CTkButton(botoes_resumo, text="Copiar resumo", command=copiar_resumo, width=275, height=40, font=("Terminal", 14, "bold")).grid(row=0, column=0, padx=5)
    ctk.CTkButton(botoes_resumo, text="Imprimir resumo", command=imprimir_resumo, width=275, height=40, font=("Terminal", 14, "bold")).grid(row=0, column=1, padx=5)
    ctk.CTkButton(janela,text="Voltar ao Menu",command=voltar_para_menu,width=560,height=40,font=("Terminal", 15, "bold"),fg_color="#c0392b",hover_color="#922b21").pack(pady=5)