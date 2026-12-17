import sys

if len(sys.argv) != 2:
    print("Uso: resumo.py NOME", file=sys.stderr)
    raise SystemExit(2)
print(f"Olá, {sys.argv[1]}")
