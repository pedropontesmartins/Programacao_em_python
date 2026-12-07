import os
import platform

def limpar_tela():
  if platform.system() == "Windows":
    os.system("cls")
  else:
    os.system("clear")
