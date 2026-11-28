import sys


def ler_arquivo(caminho):
    processos = []
    with open(caminho) as arquivo:
        for numero_linha, linha in enumerate(arquivo, start=1):
            if not linha.strip():
                continue
            try:
                ci, texto_rajadas = linha.split(":")
                ci = int(ci)
                rajadas = [int(valor) for valor in texto_rajadas.split(",")]
            except ValueError:
                sys.exit(f"Erro na linha {numero_linha}: formato esperado <CI>: <TCPU1>, <TES1>, ..., <TCPUN>")
            if len(rajadas) % 2 == 0:
                sys.exit(f"Erro na linha {numero_linha}: o processo deve terminar com uma rajada de CPU")
            processos.append({
                "id": numero_linha,
                "ci": ci,
                "rajadas": rajadas,
                "indice": 0,
                "restante": rajadas[0],
                "estado": "novo",
                "termino": None,
            })
    return processos


def simular(processos, algoritmo, quantum):
    futuros = sorted(processos, key=lambda p: (p["ci"], p["id"]))
    fila_prontos = []
    bloqueados = []
    concluidos = []
    executando = None
    quantum_usado = 0
    ciclos_ocupada = 0
    ciclo = 0

    while len(concluidos) < len(processos):
        while futuros and futuros[0]["ci"] == ciclo:
            processo = futuros.pop(0)
            processo["estado"] = "pronto"
            fila_prontos.append(processo)

        for processo in list(bloqueados):
            if processo["restante"] == 0:
                bloqueados.remove(processo)
                processo["indice"] += 1
                processo["restante"] = processo["rajadas"][processo["indice"]]
                processo["estado"] = "pronto"
                fila_prontos.append(processo)

        if algoritmo == "rr" and executando is not None and quantum_usado == quantum:
            executando["estado"] = "pronto"
            fila_prontos.append(executando)
            executando = None

        if executando is None and fila_prontos:
            executando = fila_prontos.pop(0)
            executando["estado"] = "executando"
            quantum_usado = 0

        cpu = f"P{executando['id']}" if executando else "ociosa"
        fila = [f"P{p['id']}" for p in fila_prontos]
        es = [f"P{p['id']}" for p in bloqueados]
        print(f"Ciclo {ciclo}: CPU={cpu} | Prontos={fila} | E/S={es}")

        if executando is not None:
            executando["restante"] -= 1
            quantum_usado += 1
            ciclos_ocupada += 1

        for processo in bloqueados:
            processo["restante"] -= 1

        if executando is not None and executando["restante"] == 0:
            executando["indice"] += 1
            if executando["indice"] == len(executando["rajadas"]):
                executando["termino"] = ciclo + 1
                executando["estado"] = "terminado"
                concluidos.append(executando)
            else:
                executando["restante"] = executando["rajadas"][executando["indice"]]
                executando["estado"] = "bloqueado"
                bloqueados.append(executando)
            executando = None

        ciclo += 1

    return ciclo, ciclos_ocupada


def calcular_metricas(processos, total_ciclos, ciclos_cpu_ocupada):
    retornos = [p["termino"] - p["ci"] for p in processos]
    return {
        "vazao": len(processos) / total_ciclos,
        "tempo_retorno": {p["id"]: p["termino"] - p["ci"] for p in processos},
        "tempo_retorno_medio": sum(retornos) / len(retornos),
        "tempo_resposta_medio": sum(retornos) / len(retornos),
        "utilizacao_cpu": ciclos_cpu_ocupada / total_ciclos,
    }


def main():
    uso = "Uso: python simulador.py <arquivo> pcps\n     python simulador.py <arquivo> rr <quantum>"
    if len(sys.argv) < 3:
        sys.exit(uso)

    caminho = sys.argv[1]
    algoritmo = sys.argv[2]
    quantum = None

    if algoritmo not in ("pcps", "rr"):
        sys.exit(f"Algoritmo desconhecido: {algoritmo}\n{uso}")

    if algoritmo == "rr":
        if len(sys.argv) < 4 or not sys.argv[3].isdigit() or int(sys.argv[3]) <= 0:
            sys.exit(f"O round-robin precisa de um quantum inteiro maior que zero.\n{uso}")
        quantum = int(sys.argv[3])

    try:
        processos = ler_arquivo(caminho)
    except FileNotFoundError:
        sys.exit(f"Arquivo nao encontrado: {caminho}")

    total_ciclos, ciclos_cpu_ocupada = simular(processos, algoritmo, quantum)
    metricas = calcular_metricas(processos, total_ciclos, ciclos_cpu_ocupada)

    print()
    print(f"Algoritmo: {algoritmo}" + (f" | Quantum: {quantum}" if quantum else ""))
    print(f"Total de ciclos: {total_ciclos}")
    print()
    print("Processo | CI | Termino | Tempo de retorno")
    for processo in processos:
        print(f"P{processo['id']:<7} | {processo['ci']:<2} | {processo['termino']:<7} | {metricas['tempo_retorno'][processo['id']]}")
    print()
    print(f"Vazao (processos/ciclo): {metricas['vazao']:.4f}")
    print(f"Tempo de retorno medio: {metricas['tempo_retorno_medio']:.4f}")
    print(f"Tempo de resposta medio: {metricas['tempo_resposta_medio']:.4f}")
    print(f"Utilizacao da CPU: {metricas['utilizacao_cpu'] * 100:.2f}%")


if __name__ == "__main__":
    main()
