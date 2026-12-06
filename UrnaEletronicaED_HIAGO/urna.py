import pickle
import matplotlib.pyplot as plt

cargos = {
    "F": ("Deputado Federal", 4),
    "E": ("Deputado Estadual", 5),
    "S": ("Senador", 3),
    "G": ("Governador", 2),
    "P": ("Presidente", 2)
}


def menu():
    print("\n===== URNA ELETRÔNICA =====")
    print("1 - Ler arquivo de candidatos")
    print("2 - Ler arquivo de eleitores")
    print("3 - Iniciar votação")
    print("4 - Apurar votos")
    print("5 - Mostrar resultados")
    print("6 - Fechar programa")


def ler_candidatos():
    candidatos = []

    nome_arquivo = input("Digite o nome do arquivo de candidatos: ")

    try:
        with open(nome_arquivo, "r", encoding="utf-8") as arquivo:

            for linha in arquivo:
                if linha.strip() == "":
                    continue

                dados = [
                    campo.strip()
                    for campo in linha.strip().split(";")
                ]

                if len(dados) != 5:
                    print("Linha de candidato inválida:", linha.strip())
                    continue

                candidato = {
                    "numero": dados[0],
                    "nome": dados[1],
                    "partido": dados[2],
                    "cargo": dados[3].upper(),
                    "estado": dados[4].upper()
                }

                candidatos.append(candidato)

        print("Candidatos carregados com sucesso!")
        return candidatos

    except FileNotFoundError:
        print("Arquivo não encontrado!")
        return []


def ler_eleitores():
    eleitores = []

    nome_arquivo = input("Digite o nome do arquivo de eleitores: ")

    try:
        with open(nome_arquivo, "r", encoding="utf-8") as arquivo:

            for linha in arquivo:
                if linha.strip() == "":
                    continue

                dados = [
                    campo.strip()
                    for campo in linha.strip().split(";")
                ]

                if len(dados) != 5:
                    print("Linha de eleitor inválida:", linha.strip())
                    continue

                eleitor = {
                    "nome": dados[0],
                    "rg": dados[1],
                    "titulo": dados[2],
                    "municipio": dados[3],
                    "estado": dados[4].upper()
                }

                eleitores.append(eleitor)

        print("Eleitores carregados com sucesso!")
        return eleitores

    except FileNotFoundError:
        print("Arquivo não encontrado!")
        return []


def salvar_voto(voto):
    with open("votos.bin", "ab") as arquivo:
        pickle.dump(voto, arquivo)

    print("Voto salvo com sucesso!")


def carregar_titulos_votados():
    titulos = []

    try:
        with open("votos.bin", "rb") as arquivo:

            while True:
                try:
                    voto = pickle.load(arquivo)

                    if "titulo" in voto:
                        titulos.append(voto["titulo"])

                except EOFError:
                    break

    except FileNotFoundError:
        pass

    return titulos


def apurar_votos(candidatos):

    resultados = {
        "nominais": {},
        "brancos": 0,
        "nulos": 0,
        "total_cedulas": 0
    }

    for candidato in candidatos:
        chave = (candidato["cargo"], candidato["numero"])
        resultados["nominais"][chave] = 0

    try:
        with open("votos.bin", "rb") as arquivo:

            while True:
                try:
                    voto = pickle.load(arquivo)

                    resultados["total_cedulas"] += 1

                    for codigo in cargos:

                        numero = voto[codigo]

                        if numero == "B":
                            resultados["brancos"] += 1

                        elif numero == "N":
                            resultados["nulos"] += 1

                        else:
                            chave = (codigo, numero)

                            if chave not in resultados["nominais"]:
                                resultados["nominais"][chave] = 0

                            resultados["nominais"][chave] += 1

                except EOFError:
                    break

        print("Apuração realizada com sucesso!")
        return resultados

    except FileNotFoundError:
        print("Arquivo de votos não encontrado!")
        return None


def mostrar_resultados(resultados, candidatos, eleitores):

    total_nominais = sum(resultados["nominais"].values())

    with open("boletim.txt", "w", encoding="utf-8") as arquivo:

        arquivo.write("APURAÇÃO DOS VOTOS\n")
        arquivo.write("==============================\n\n")

        arquivo.write(
            "Eleitores aptos: " + str(len(eleitores)) + "\n"
        )

        arquivo.write(
            "Cédulas registradas: " +
            str(resultados["total_cedulas"]) + "\n"
        )

        arquivo.write(
            "Total de votos nominais: " +
            str(total_nominais) + "\n"
        )

        arquivo.write(
            "Votos brancos (somando os cinco cargos): " +
            str(resultados["brancos"]) + "\n"
        )

        arquivo.write(
            "Votos nulos (somando os cinco cargos): " +
            str(resultados["nulos"]) + "\n\n"
        )

        arquivo.write("RESULTADOS POR CANDIDATO\n")
        arquivo.write("==============================\n\n")

        for candidato in candidatos:

            codigo = candidato["cargo"]
            numero = candidato["numero"]

            chave = (codigo, numero)

            quantidade = resultados["nominais"].get(chave, 0)

            total_cargo = 0

            for outra_chave, votos in resultados["nominais"].items():
                if outra_chave[0] == codigo:
                    total_cargo += votos

            if total_cargo > 0:
                porcentagem = (quantidade / total_cargo) * 100
            else:
                porcentagem = 0

            nome_cargo = cargos[codigo][0]

            arquivo.write(
                "Candidato: " + candidato["nome"] +
                " | Número: " + numero +
                " | Partido: " + candidato["partido"] +
                " | Cargo: " + nome_cargo +
                " | Estado: " + candidato["estado"] +
                " | Votos: " + str(quantidade) +
                " (" + str(round(porcentagem, 2)) + "%)\n"
            )

    print("Boletim gerado com sucesso!")


def iniciar_votacao(candidatos, eleitores, titulos_votados):

    uf_urna = input("Informe a UF da urna: ").strip().upper()

    while True:

        titulo = input("\nInforme o Título de Eleitor: ").strip()

        eleitor_encontrado = None

        for eleitor in eleitores:
            if eleitor["titulo"] == titulo:
                eleitor_encontrado = eleitor
                break

        if eleitor_encontrado is None:
            print("Eleitor não encontrado!")
            continue

        if titulo in titulos_votados:
            print("Este eleitor já votou!")
            continue

        print("\nEleitor:", eleitor_encontrado["nome"])
        print("Estado:", eleitor_encontrado["estado"])

        voto = {
            "UF": uf_urna,
            "titulo": titulo
        }

        for codigo, informacoes in cargos.items():

            nome_cargo = informacoes[0]
            digitos = informacoes[1]

            while True:

                print("\nVotação para", nome_cargo)

                numero = input("Informe seu voto: ").upper().strip()

                candidato_encontrado = None

                if numero == "B":
                    print("Voto em Branco")

                elif numero == "N":
                    print("Voto Nulo")

                elif numero.isdigit() and len(numero) == digitos:

                    for candidato in candidatos:

                        if (
                            candidato["numero"] == numero
                            and candidato["cargo"] == codigo
                        ):

                            if (
                                codigo == "P"
                                or candidato["estado"] == eleitor_encontrado["estado"]
                            ):

                                candidato_encontrado = candidato
                                break

                    if candidato_encontrado is None:
                        numero = "N"
                        print("Candidato não encontrado! Voto Nulo.")

                    else:
                        print("Candidato:", candidato_encontrado["nome"])
                        print("Partido:", candidato_encontrado["partido"])

                else:
                    numero = "N"
                    print("Número inválido! Voto Nulo.")

                confirmacao = input("Confirma (S ou N)? ").upper().strip()

                if confirmacao == "S":
                    voto[codigo] = numero
                    break

                elif confirmacao == "N":
                    print("Digite novamente seu voto.")

                else:
                    print("Confirmação inválida!")

        print("\nVotação dos cinco cargos concluída!")

        salvar_voto(voto)

        titulos_votados.append(titulo)

        while True:

            novo_voto = input(
                "Registrar novo voto (S ou N)? "
            ).upper().strip()

            if novo_voto == "S":
                break

            elif novo_voto == "N":
                return

            else:
                print("Digite S ou N.")


def main():

    candidatos = []
    eleitores = []
    resultados = None

    titulos_votados = carregar_titulos_votados()

    while True:

        menu()

        opcao = input("\nEscolha uma opção: ")

        if opcao == "1":

            candidatos = ler_candidatos()
            resultados = None

        elif opcao == "2":

            eleitores = ler_eleitores()
            resultados = None

        elif opcao == "3":

            if candidatos and eleitores:

                iniciar_votacao(
                    candidatos,
                    eleitores,
                    titulos_votados
                )

            else:
                print("Carregue os candidatos e eleitores primeiro!")

        elif opcao == "4":

            if candidatos and eleitores:
                resultados = apurar_votos(candidatos)

            else:
                print("Carregue os candidatos e eleitores primeiro!")

        elif opcao == "5":

            if resultados is not None:

                mostrar_resultados(
                    resultados,
                    candidatos,
                    eleitores
                )

            else:
                print("Realize a apuração primeiro!")

        elif opcao == "6":

            print("Encerrando o programa...")
            break

        else:
            print("Opção inválida!")


main()
