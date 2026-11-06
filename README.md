# algoritmos-estudos

Estudos de algoritmos por casos de operação. O primeiro caso é uma fila prioritária
para leads de uma assessoria B3 fictícia, com uma implementação usando `heapq` e
outra por varredura para conferir o resultado. Só esse caso está pronto.

English: Algorithm studies using synthetic business cases. The first case is a
priority queue with deterministic tie-breaking, lazy invalidation and a linear
reference implementation. Runtime uses only the Python standard library.

## Instalar e rodar

Requer Python 3.11 ou superior. Na raiz do projeto:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
algoritmos-estudos fila-leads --quantidade 8 --seed 42 --top 5 --reavaliacoes 3
python -m algoritmos_estudos fila-leads --quantidade 8 --seed 42 --top 5 --reavaliacoes 3 --json
```

A instalação precisa baixar as dependências. Depois dela, CLI e testes funcionam
offline. O runtime só usa a biblioteca padrão; `pytest` e `ruff` ficam no extra
`dev`. Esses comandos foram executados localmente em Python 3.14. A CI está
configurada para 3.11 e 3.13, mas ainda não foi executada no GitHub.

Sem opções, `fila-leads` gera 20 leads com seed 42, atende até 5 e não reavalia.
`--reavaliacoes` escolhe leads com reposição e novos scores inteiros de 0 a 100,
antes de qualquer atendimento. Usa um `random.Random` local iniciado com a mesma
seed do gerador, em uma sequência separada. Um lead pode ser reavaliado mais de
uma vez. Com quantidade zero, nenhuma reavaliação é aplicada; a saída distingue
quantas foram solicitadas e quantas foram aplicadas.

`--top` maior que a fila atende todos. `--top 0` não atende ninguém. Quantidade,
top e reavaliações negativos são erros do `argparse`. A seed aceita qualquer
inteiro. `--json` inclui `dados_sinteticos: true`, parâmetros, reavaliações
aplicadas, leads atendidos e quantidade restante.

## Um atendimento, passo a passo

O comando de texto acima gerou oito leads, aplicou três reavaliações e atendeu
cinco. Esta é a saída real:

```text
Dados sintéticos: assessoria B3 fictícia.
Gerados: 8 | Seed: 42 | Reavaliações aplicadas: 3/3
lead-000007 | score=100 | recebido_em=1 min | ativo=FICTC11
lead-000006 | score=100 | recebido_em=4 min | ativo=FICTA3
lead-000002 | score=40 | recebido_em=0 min | ativo=FICTC11
lead-000004 | score=31 | recebido_em=0 min | ativo=FICTA3
lead-000000 | score=20 | recebido_em=0 min | ativo=FICTC11
Atendidos: 5 | Restantes: 3
```

Os dois primeiros têm score 100. O `lead-000007` chegou no minuto 1, antes do
`lead-000006`, que chegou no minuto 4, então é atendido primeiro. O score 31 do
`lead-000004` veio de uma reavaliação. Três leads continuam na fila.

O gerador usa apenas cinco faixas de score e cinco minutos possíveis para criar
empates frequentes. Não consulta o relógio e não altera o gerador aleatório global.
Todos os IDs são sintéticos. `FICTA3`, `FICTB4` e `FICTC11` são códigos inventados:
têm cinco letras antes dos dígitos, um formato escolhido de propósito para não
corresponder aos códigos de negociação da B3. Não há cotação ou ativo real aqui.

## Modelo e contrato

As classes `Lead`, `FilaDeLeads`, `FilaSimples` e a função
`gerar_leads(quantidade, seed)` estão em `algoritmos_estudos.fila_leads`.

`Lead` é imutável e valida os campos na criação:

- `lead_id`: texto não vazio, com pelo menos um caractere que não seja espaço.
- `score`: inteiro entre 0 e 100, inclusive; booleanos não são aceitos.
- `recebido_em`: inteiro não negativo, em minutos desde o início do dataset;
  booleanos não são aceitos.
- `ativo_interesse`: cinco letras maiúsculas ASCII seguidas de um ou dois dígitos.

A chave de prioridade é `(-score, recebido_em, lead_id)`: maior score, depois
chegada mais antiga, depois menor ID em ordem lexicográfica. A ordem de inserção
não participa do desempate.

As duas filas oferecem o mesmo contrato:

| Operação | Resultado |
| --- | --- |
| `adicionar(lead)` | Insere; ID já ativo causa `ValueError` |
| `reavaliar(lead_id, novo_score)` | Substitui só o score e valida o novo valor |
| `remover(lead_id)` | Retira o lead ativo |
| `espiar()` | Retorna o próximo sem atender |
| `proximo()` | Retorna e retira o próximo |
| `len(fila)` | Conta apenas leads ativos |
| `lead_id in fila` | Consulta apenas IDs ativos |

As três operações de alteração retornam `None`. Remover ou reavaliar um ID ausente
causa `KeyError`. Consultar ou atender uma fila vazia causa `IndexError`. Validação
inválida causa `ValueError` e não altera a fila. Um ID removido pode ser readicionado;
a rejeição de IDs ativos repetidos não implementa deduplicação de leads.

## Invariantes e invalidação

Cada ID tem no máximo uma entrada ativa. Reavaliar preserva ID, chegada e ativo,
e não muda o tamanho da fila. Espiar também não muda seu tamanho lógico.

No heap, toda inserção recebe uma versão nova, inclusive reavaliações para o
mesmo score. Um dicionário aponta a versão ativa de cada ID. Entradas antigas são
descartadas quando chegam ao topo. Assim, remover e readicionar o mesmo objeto
com a mesma prioridade não ressuscita a entrada anterior nem duplica atendimento.

Os testes cobrem filas vazias, um elemento, empates, permutações de inserção,
validação, operações inválidas e reinserção. O teste diferencial executa 500
operações por seed em dez seeds, compara as duas filas e confere o estado com um
modelo separado. Também há testes do gerador, da CLI e dos dois pontos de entrada
por subprocesso, com `PYTHONHASHSEED` diferentes.

## Complexidade e alternativas

Considere `n` leads ativos, `h` entradas físicas no heap e `s` entradas obsoletas
retiradas antes de encontrar o próximo lead. Custos de dicionário são médios.
Para filas vazias ou unitárias, leia os logaritmos abaixo como pelo menos O(1).

| Operação | Heap com invalidação | Varredura com `min` | Lista ordenada |
| --- | --- | --- | --- |
| Adicionar | O(log h) | O(1) | O(n) |
| Reavaliar | O(log h) | O(1) | O(n) |
| Remover por ID | O(1), remoção lógica | O(1) | O(n) |
| Espiar | O(1) sem lixo no topo; O(s log h) ao limpar | O(n) | O(1) |
| Atender próximo | O((s + 1) log h) | O(n) | O(1) |
| Consultar ID | O(1) | O(1) | O(n) |
| Memória | O(n + h) | O(n) | O(n) |

A lista ordenada da tabela é uma alternativa não implementada, sem índice
auxiliar e com o melhor lead no final, para retirá-lo com `pop()` em O(1).
`bisect` encontra a posição em O(log n), mas deslocar os elementos ainda custa
O(n). Em todas as opções, consultar o tamanho custa O(1).

A invalidação adia trabalho: uma consulta isolada pode limpar muitas entradas,
com custo de até O(h log h). Cada entrada obsoleta é retirada no máximo uma vez,
então esse custo se distribui pelas operações que criaram as entradas. Não há
garantia de latência baixa para uma consulta específica.

A varredura é uma referência curta e pode bastar para filas pequenas. Uma lista
ordenada favorece consultas frequentes com poucas alterações. Um heap com índice
por ID permitiria alterações diretas, ao custo de manter mais invariantes.
Nenhuma dessas escolhas teve desempenho medido neste projeto.

## Verificações

Com a venv ativa:

```sh
ruff check .
ruff format --check .
pytest -q
```

Na validação local, os 79 testes passaram. As saídas de texto e JSON também foram
comparadas entre `PYTHONHASHSEED=1` e `PYTHONHASHSEED=999`. A CI em
`.github/workflows/ci.yml` executa instalação, Ruff e pytest; depois de instalar,
nenhum passo de teste ou análise precisa acessar a rede.

## Limites

- Só o primeiro caso está implementado. Deduplicação, janela móvel, busca de
  preços e grafos são casos futuros, sem implementação neste incremento.
- Não há benchmark ainda. Complexidade assintótica não é uma medição de tempo.
- Não há compactação do heap. Reavaliações e ciclos de remoção/reinserção podem
  acumular entradas obsoletas, inclusive com poucos leads ativos. Valeria
  compactar a partir das entradas ativas se o uso prolongado mostrar pressão de
  memória ou se a proporção de entradas obsoletas ficar alta com frequência.
- O gerador e a CLI materializam o dataset em memória. A fila não tem persistência
  nem sincronização para uso concorrente.
- A reprodução foi verificada no ambiente descrito. Não há promessa de saída
  idêntica entre todas as futuras versões do Python.
- Dados e scores são sintéticos. Este caso não é recomendação de investimento.

Licença MIT, conforme [LICENSE](LICENSE).
