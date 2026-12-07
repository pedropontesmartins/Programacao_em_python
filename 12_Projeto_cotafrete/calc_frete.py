#custo_unit2 = ((y *x*z)*w)*(dist *0.99*(f+1))
#custo_unit = ((y * x * z * w) * (1 + f)) * (1 + (dist * 0.02))
AEROPORTOS = {
    "1": ("Congonhas-SP", 102),
    "2": ("Guarulhos-SP", 112),
    "3": ("Campo de Marte-SP", 98),
    "4": ("Pinto Martins-CE", 2922),
    "5": ("Eduardo Gomes-AM", 6294),}

def calcular(destino_id, embalagem, y, x, z, w):
  if destino_id not in AEROPORTOS:
    raise ValueError("Destino inválido.")
  nome, dist = AEROPORTOS[destino_id]
  f = 0.015 if embalagem == "1" else 0.026
  if embalagem == "2":
    y, x, z = y / 100, x / 100, z / 100
  cubagem = y * x * z * 166.67
  if cubagem >= w:
    peso_real = cubagem
  else:
    peso_real = w
  formula = peso_real * dist * f
  return nome, dist, round(formula, 2)

def executar():
  print("\n\033[33m<<<<<<<<<< COTAÇÃO DE FRETE (Origem: Viracopos) >>>>>>>>>>\n")
  for k, (nome, dist) in AEROPORTOS.items():
    print(f"[{k}] {nome} ({dist} KM)")
  dest = input("Destino (0 para sair): ").strip()
  if dest == "0":
    return
  emb = input("Embalagem [1] Caixa (m) | [2] Container (cm): ").strip()
  if emb not in ("1", "2"):
    return print("Embalagem inválida.")
  
  try:
    un = "m" if emb == "1" else "cm"
    y = float(input(f"Altura ({un}): ").replace(",", "."))
    x = float(input(f"Largura ({un}): ").replace(",", "."))
    z = float(input(f"Profundidade ({un}): ").replace(",", "."))
    w = float(input("Peso (kg): ").replace(",", "."))
    itens = int(input("Total de itens: "))
    nome, dist, total = calcular(dest, emb, y, x, z, w)
    print(f"\nDestino: {nome} ({dist} KM) | Total: R$ {total:,.2f}\n")
  
  except ValueError:
    print("\033[31mErro: insira apenas números válidos.\033[0m")

if __name__ == "__main__":
  executar()