import customtkinter as ctk
from PIL import Image
import cal
import cal_frete

def ir_para_calc(menu_janela):
    menu_janela.withdraw()
    cal.abrir_calc(menu_janela)

def ir_para_calc_frete(menu_janela):
    menu_janela.withdraw()
    cal_frete.abrir_cotacao(menu_janela)    

def menu():
    menu_janela = ctk.CTk()
    menu_janela.geometry("800x700")
    menu_janela.resizable(False, False)
    menu_janela.title("Cota-frete menu principal")

    imagem = ctk.CTkImage(dark_image=Image.open("logo.png"), size=(250, 130))
    visualizar = ctk.CTkLabel(menu_janela, image=imagem, text="")
    visualizar.pack(pady=10)
   
    titulo = ctk.CTkLabel(menu_janela, text="Menu Principal", font=("Terminal", 32, "bold"))
    titulo.pack(pady=40)

    botao = ctk.CTkButton(menu_janela, text="Cotação de frete", font=("Terminal", 18, "bold"), width=250, height=35, command=lambda: ir_para_calc_frete(menu_janela))
    botao.pack(pady=10)

    botao1 = ctk.CTkButton(menu_janela, text="Calculadora", font=("Terminal", 18, "bold"), width=250, height=35, command=lambda: ir_para_calc(menu_janela))
    botao1.pack(pady=10)

    botao2 = ctk.CTkButton(menu_janela, text="SAIR", font=("Terminal", 18, "bold"), width=250, height=35, fg_color="red", hover_color="#950606", command=menu_janela.destroy)
    botao2.pack(pady=10) 
    
    menu_janela.mainloop()