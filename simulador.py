# USO DE IA (Claude, Anthropic)
# Como foi usada: a IA foi usada como orientador e auxiliador, ajudando na validacao dos algoritmos e dos exemplos.
# Além disso, foi utilizada para auxilio de funcoes auxiliares, tais como ler_arquivo e na formatacao dos documentos.

import sys


def ler_arquivo(caminho):
    processos = []
    with open(caminho) as arquivo:
        for numero_linha, linha in enumerate(arquivo, start=1):
            if not linha.strip():
                continue
            try:
                ci, texto_tempos = linha.split(":")
                ci = int(ci)
                tempos = [int(valor) for valor in texto_tempos.split(",")]
            except ValueError:
                sys.exit(f"Erro na linha {numero_linha}: formato esperado <CI>: <TCPU1>, <TES1>, ..., <TCPUN>")
            if len(tempos) % 2 == 0:
                sys.exit(f"Erro na linha {numero_linha}: o processo deve terminar com um tempo de CPU (TCPU)")
            if ci < 0 or any(tempo <= 0 for tempo in tempos):
                sys.exit(f"Erro na linha {numero_linha}: o CI deve ser >= 0 e os tempos devem ser maiores que zero")
            processos.append({"id": numero_linha, "ci": ci, "tempos": tempos, "estado": "novo", "termino": None})
    if not processos:
        sys.exit("Erro: o arquivo nao contem processos")
    return processos


def simular(processos, algoritmo, quantum):
    prontos = []
    bloqueados = []
    executando = None
    quantum_usado = 0
    ciclos_ocupada = 0
    terminados = 0
    ciclo = 0

    while terminados < len(processos):
        for processo in processos:
            if processo["ci"] == ciclo:
                processo["estado"] = "pronto"
                prontos.append(processo)

        for processo in processos:
            if processo["estado"] == "bloqueado" and processo["tempos"][0] == 0:
                processo["tempos"].pop(0)
                processo["estado"] = "pronto"
                bloqueados.remove(processo)
                prontos.append(processo)

        if algoritmo == "rr" and executando and quantum_usado == quantum:
            executando["estado"] = "pronto"
            prontos.append(executando)
            executando = None

        if not executando and prontos:
            executando = prontos.pop(0)
            executando["estado"] = "executando"
            quantum_usado = 0

        cpu = f"P{executando['id']}" if executando else "ociosa"
        fila = [f"P{p['id']}" for p in prontos]
        es = [f"P{p['id']}" for p in bloqueados]
        print(f"Ciclo {ciclo}: CPU={cpu} | Prontos={fila} | E/S={es}")

        if executando:
            executando["tempos"][0] -= 1
            quantum_usado += 1
            ciclos_ocupada += 1

        for processo in bloqueados:
            processo["tempos"][0] -= 1

        if executando and executando["tempos"][0] == 0:
            executando["tempos"].pop(0)
            if executando["tempos"]:
                executando["estado"] = "bloqueado"
                bloqueados.append(executando)
            else:
                executando["estado"] = "terminado"
                executando["termino"] = ciclo + 1
                terminados += 1
            executando = None

        ciclo += 1

    return ciclo, ciclos_ocupada


def calcular_metricas(processos, total_ciclos, ciclos_ocupada):
    retornos = [p["termino"] - p["ci"] for p in processos]
    return {
        "retornos": retornos,
        "vazao": len(processos) / total_ciclos,
        "tempo_retorno_medio": sum(retornos) / len(retornos),
        "tempo_resposta_medio": sum(retornos) / len(retornos),
        "utilizacao_cpu": ciclos_ocupada / total_ciclos,
    }


def main():
    uso = "Uso: python simulador.py <arquivo> pcps\n     python simulador.py <arquivo> rr <quantum>"
    if len(sys.argv) < 3 or sys.argv[2] not in ("pcps", "rr"):
        sys.exit(uso)

    caminho, algoritmo = sys.argv[1], sys.argv[2]
    quantum = None
    if algoritmo == "rr":
        try:
            quantum = int(sys.argv[3])
        except (IndexError, ValueError):
            quantum = 0
        if quantum <= 0:
            sys.exit(f"O round-robin precisa de um quantum inteiro maior que zero.\n{uso}")

    try:
        processos = ler_arquivo(caminho)
    except FileNotFoundError:
        sys.exit(f"Arquivo nao encontrado: {caminho}")

    total_ciclos, ciclos_ocupada = simular(processos, algoritmo, quantum)
    metricas = calcular_metricas(processos, total_ciclos, ciclos_ocupada)

    print()
    print(f"Algoritmo: {algoritmo}" + (f" | Quantum: {quantum}" if quantum else ""))
    print(f"Total de ciclos: {total_ciclos}")
    print()
    print("Processo | CI    | Termino | Tempo de retorno")
    for processo, retorno in zip(processos, metricas["retornos"]):
        print(f"P{processo['id']:<7} | {processo['ci']:<5} | {processo['termino']:<7} | {retorno}")
    print()
    print(f"Vazao (processos/ciclo): {metricas['vazao']:.4f}")
    print(f"Tempo de retorno medio: {metricas['tempo_retorno_medio']:.4f}")
    print(f"Tempo de resposta medio: {metricas['tempo_resposta_medio']:.4f}")
    print(f"Utilizacao da CPU: {metricas['utilizacao_cpu'] * 100:.2f}%")


if __name__ == "__main__":
    main()
