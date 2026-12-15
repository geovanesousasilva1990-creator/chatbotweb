from database import importar_biblia


def main():
    quantidade = importar_biblia("biblia.json")
    print(f"Importados {quantidade} versículos com sucesso.")


if __name__ == "__main__":
    main()
