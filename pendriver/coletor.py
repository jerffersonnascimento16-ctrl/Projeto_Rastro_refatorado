import json
import subprocess
import urllib.request

URL = "http://127.0.0.1:5000/api/notebooks"


def pegar(comando):
  saida = subprocess.check_output(comando, shell=True).decode(
      errors="ignore"
  )
  linhas = [l.strip() for l in saida.splitlines() if l.strip()]
  return linhas[1] if len(linhas) > 1 else "Não identificado"


def pegar_armazenamento():
  """Identifica tipo (NVMe, SSD ou HD) e capacidade em GB via PowerShell."""
  cmd = (
      'powershell -NoProfile -Command "'
      "Get-PhysicalDisk | Where-Object { $_.BusType -ne 'USB' } | "
      "ForEach-Object { "
      "$tipo = if ($_.BusType -eq 'NVMe') { 'NVMe' } "
      "elseif ($_.MediaType -eq 'SSD') { 'SSD' } "
      "elseif ($_.MediaType -eq 'HDD') { 'HD' } "
      "else { $_.MediaType }; "
      "$gb = [math]::Round($_.Size / 1GB); "
      "Write-Output ($tipo + ' ' + $gb + 'GB') "
      '}"'
  )
  try:
    saida = subprocess.check_output(cmd, shell=True).decode(errors="ignore")
    discos = [l.strip() for l in saida.splitlines() if l.strip()]
    if discos:
      return " + ".join(discos)
  except Exception:
    pass

  # Plano B caso o Windows seja muito antigo e não suporte Get-PhysicalDisk
  return pegar("wmic diskdrive get model")


ram_bytes = pegar("wmic computersystem get totalphysicalmemory")
ram_gb = round(int(ram_bytes) / (1024**3)) if ram_bytes.isdigit() else 0

dados = json.dumps({
    "fabricante": pegar("wmic csproduct get vendor"),
    "modelo": pegar("wmic csproduct get name"),
    "serial_fabricante": pegar("wmic bios get serialnumber"),
    "processador": pegar("wmic cpu get name"),
    "ram_gb": ram_gb,
    "armazenamento": pegar_armazenamento(),
}).encode("utf-8")

req = urllib.request.Request(
    URL, data=dados, headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req) as resp:
  res = json.loads(resp.read().decode())
  print("\n==========================================")
  print("  ANOTE", res.get("codigo_etiqueta"))
  print("==========================================")
  print(dados)
input("\nPressione ENTER para fechar...")

