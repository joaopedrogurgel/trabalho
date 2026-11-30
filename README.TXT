SIMULADOR DE ESCALONADOR DE PROCESSOS
Sistemas Operacionais - Prof. Nilton Luiz Queiroz Junior - UEM

Alunos: Joao Pedro Medeiros Gurgel (RA 145118) / Pedro Henrique Nishida Sarri (RA 145114)


1. DESCRIÇÃO

   Simula a execução de um conjunto de processos descritos em um arquivo
   de logs, com dois algoritmos de escalonamento:

   - pcps : primeiro a chegar, primeiro a ser servido (não preemptivo)
   - rr   : round-robin (preemptivo, com quantum em ciclos de clock)

   Ao final, mostra o tempo de retorno de cada processo, a vazão, o tempo
   de retorno médio, o tempo de resposta médio e a utilização da CPU.


2. REQUISITOS

   - Python 3.6 ou superior.
   - Como escolha da nossa equipe, escolhemos usar so bibliotecas nativas.Não é preciso instalar nenhuma biblioteca.
   - Não há etapa de compilação (Python é interpretado).
3. EXECUÇÃO (PASSO A PASSO)

   1) Abra um terminal na pasta do trabalho (onde está o simulador.py).
   2) Execute um dos comandos abaixo:

      python3 simulador.py <arquivo> pcps
      python3 simulador.py <arquivo> rr <quantum>

   Exemplos:

      python3 simulador.py entradas/exemplo_figura1.txt pcps
      python3 simulador.py entradas/misto.txt rr 4

   Para salvar a saída em um arquivo:

      python3 simulador.py entradas/misto.txt rr 4 > saida.txt

   (No Windows, o comando pode ser "python" no lugar de "python3".)


4. PARAMETRIZAÇÃO

   Os parâmetros são passados na linha de comando, nesta ordem:

   <arquivo>   Caminho do arquivo de entrada (obrigatório).

   <algoritmo> Algoritmo de escalonamento (obrigatório):
                 pcps -> primeiro a chegar, primeiro a ser servido
                 rr   -> round-robin

   <quantum>   Tamanho do quantum em ciclos de clock, número inteiro
               maior que zero. Obrigatório apenas para o rr.
               Se for informado junto com pcps, é ignorado.

   Se algum parâmetro estiver errado, o simulador para e mostra uma
   mensagem explicando o uso correto.


5. FORMATO DO ARQUIVO DE ENTRADA

   Arquivo de texto em que cada linha representa um processo:

      <CI>: <TCPU1>, <TES1>, <TCPU2>, <TES2>, ..., <TCPUN>

   CI    : ciclo de clock em que o processo inicia no sistema
   TCPUi : ciclos de clock que o processo precisa na CPU
   TESi  : ciclos de clock que o processo gasta na E/S

   - Cada linha começa e termina com um tempo de CPU (TCPU), portanto a
     quantidade de valores depois do ":" é sempre ímpar.
   - As linhas não são numeradas (a numeração da Figura 1 do enunciado
     foi considerada apenas numeração da figura).
   - Linhas vazias são ignoradas.
   - O CI deve ser maior ou igual a zero e todos os tempos (TCPU e TES)
     devem ser maiores que zero.
   - Se alguma linha estiver fora do formato, o simulador para e informa
     o número da linha.

   Exemplo (entradas/exemplo_figura1.txt):

      0: 3, 9, 5, 15, 2
      1: 15, 5, 3
      4: 6, 1, 25, 2, 23, 4, 9
      5: 1, 20, 3, 25, 2
      9: 7, 2, 9, 1, 8, 1, 20, 1, 18, 3, 9

   Arquivos de entrada incluídos na pasta "entradas":

      exemplo_figura1.txt : exemplo da Figura 1 do enunciado
      cpu_bound.txt       : processos orientados à CPU (surtos de CPU
                            longos e poucas E/S)
      io_bound.txt        : processos orientados à E/S (surtos de CPU
                            curtos e muitas E/S)
      misto.txt           : mistura de processos CPU-bound e I/O-bound


6. SAÍDA

   - Uma linha por ciclo de clock mostrando o processo na CPU (ou
     "ociosa"), a fila de prontos e os processos em E/S.
   - Tabela com CI, ciclo de término e tempo de retorno de cada processo.
   - Métricas: vazão (processos concluídos por ciclo), tempo de retorno
     médio, tempo de resposta médio e utilização da CPU.

   Os processos são identificados pelo número da linha no arquivo
   (P1 = processo da linha 1).


7. PREMISSAS ADOTADAS

   Do enunciado:
   - Uma única CPU; um processo em execução por vez.
   - Uma interrupção de relógio por ciclo de clock.
   - Tempo de troca de contexto e de tratamento de interrupção
     desconsiderados.

   Definidas pela dupla (não especificadas no enunciado):
   - A E/S de processos diferentes acontece ao mesmo tempo (cada
     processo usa seu próprio dispositivo).
   - Um processo pode executar no mesmo ciclo em que chega (CI) ou em
     que termina sua E/S, se a CPU estiver livre.
   - A E/S começa a contar no ciclo seguinte ao fim do surto de CPU.
   - Quando vários eventos ocorrem no mesmo ciclo, a ordem de entrada
     na fila de prontos é: chegada de novos processos, fim de E/S e,
     por último, o processo que sofreu preempção por fim de quantum.
     Eventos do mesmo tipo seguem a ordem das linhas do arquivo.
   - O término de um processo é registrado no ciclo seguinte ao seu
     último ciclo de execução.
   - Tempo de retorno = término - CI. O tempo de resposta segue a mesma
     definição (tempo até a conclusão), conforme o exemplo do slide de
     escalonamento.
   - Vazão = processos concluídos / total de ciclos.
   - Além dos três estados do slide (pronto, em execução e bloqueado),
     o simulador usa os rótulos "novo" e "terminado" apenas para
     controle interno.
