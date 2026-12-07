import customtkinter as ctk
from PIL import Image
import cal

def ir_para_calc():
    menu.destroy()
    cal.abrir_calc()

ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("green")

def menu_p():
    menu = ctk.CTk()

    menu.geometry("800x550")
    menu.resizable(False,False)
    menu.title("Cota-frete menu principal")

    imagem = ctk.CTkImage(dark_image=Image.open("logo.png"), size=(250, 130))
    visualizar = ctk.CTkLabel(menu, image=imagem, text="")
    visualizar.pack(pady=10)
   
    titulo = ctk.CTkLabel(menu, text="Menu Principal", font=("Terminal", 32, "bold",))
    titulo.pack(pady=40)

    botao= ctk.CTkButton(menu, text="Cotação de frete", font=("Terminal", 18, "bold"),width=250,height=35,)
    botao.pack(pady=10)

    botao1= ctk.CTkButton(menu, text="Calculadora", font=("Terminal", 18, "bold"),width=250,height=35,command=ir_para_calc)
    botao1.pack(pady=10)

    botao2= ctk.CTkButton(menu, text="SAIR", font=("Terminal", 18, "bold"),width=250,height=35,fg_color="red", hover_color="#950606")
    botao2.pack(pady=10) 
    menu.mainloop()