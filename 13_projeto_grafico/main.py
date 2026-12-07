import customtkinter as ctk
from PIL import Image
import menu
SENHA = "123"
EMAIL = "dev@mail.etc"

def ir_para_sistema():
    janela.destroy()
    menu.menu_p()

def valida_loggin():
    email_digitado = email.get()
    senha_digitada = senha.get()

    if EMAIL == email_digitado and SENHA == senha_digitada:
        status_login.configure(text="Loggin efetuado com sucesso!", text_color="green", font=("Terminal", 12, "bold"))
        botao.configure(state="disabled")
        janela.after(500, ir_para_sistema)
    else:
        status_login.configure(text="Loggin e/ou senha incorretos!", text_color="red", font=("Terminal", 12, "bold"))

ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("green")

janela = ctk.CTk()

janela.geometry("800x550")
janela.resizable(False,False)

janela.title("Login do Sistema")

titulo = ctk.CTkLabel(janela, text="Bem vindo ao Cota Frete!", font=("Terminal", 21, "bold",))
titulo.pack(pady=40)

imagem = ctk.CTkImage(dark_image=Image.open("logo.png"), size=(250, 130))
visualizar = ctk.CTkLabel(janela, image=imagem, text="")
visualizar.pack(pady=10)

email= ctk.CTkEntry(janela, placeholder_text="digite seu email:",width=300,height=40,font=("Terminal",16))
email.pack(pady=10)

senha= ctk.CTkEntry(janela,placeholder_text="digite sua senha:",width=300,height=40,font=("Terminal",16),show="*", )
senha.pack(pady=10)

botao= ctk.CTkButton(janela, text="entrar", font=("Terminal", 18, "bold"),width=150,height=35, command=valida_loggin, hover_color="grey")
botao.pack(pady=10)

status_login= ctk.CTkLabel(janela, text="")
status_login.pack(pady=10)


janela.mainloop()

