# AssinaRadar — API de análise de gastos

Serviço REST independente em Python/FastAPI para analisar custos de assinaturas digitais. Recebe uma carteira em centavos BRL e responde com resumo, distribuição por categoria, projeção ou economia simulada. Não possui banco: a persistência pertence à API principal.

## Instalação e execução local

Requer Python 3.12. No Windows/PowerShell, na raiz deste repositório:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Em Linux/macOS, substitua `.venv\Scripts\python` por `.venv/bin/python`.

Swagger: http://localhost:8001/docs. OpenAPI: http://localhost:8001/openapi.json.

## Docker

```powershell
docker build -t assinaradar-analytics .
docker run --rm -p 127.0.0.1:8001:8001 assinaradar-analytics
```

Para executar os três serviços, mantenha este repositório e `assinaradar-web` ao lado de `assinaradar-api` e execute `docker compose up --build -d` na raiz da API principal. Não inicie simultaneamente o contêiner isolado e o Compose na mesma porta.

## Contrato

```json
{
  "itens": [
    {"id": 1, "categoria": "produtividade", "valor_centavos_brl": 3000, "periodicidade": "mensal"},
    {"id": 2, "categoria": "lazer", "valor_centavos_brl": 12000, "periodicidade": "anual"}
  ]
}
```

| Método | Rota | Resultado |
| --- | --- | --- |
| POST | `/resumo` | Quantidade, custo mensal equivalente e anual |
| POST | `/categorias` | Custo e participação percentual por categoria |
| POST | `/projecao` | Série acumulada e total; adicione `"meses": 6` ao corpo |
| POST | `/economia` | Economia mensal/anual e novo custo; adicione `"excluir_ids": [1]` |

No exemplo, o total mensal é R$ 40,00 e o anual é R$ 480,00. Em seis meses, R$ 240,00. Retirar o ID 1 economiza R$ 30,00/mês e R$ 360,00/ano.

As quatro rotas são operações reais de cálculo, documentadas no Swagger. Não é necessário implementar CRUD neste componente: o requisito dos quatro métodos HTTP é atendido na API principal. `/health` é uma rota operacional, fora da contagem.

## Regras

- IDs positivos e únicos; categorias não vazias.
- Valores de entrada inteiros em centavos, de zero até 1.000.000.000.000; zero permite conversões abaixo de um centavo arredondadas pela API principal.
- Mensalidade equivalente = valor mensal, ou valor anual dividido por 12.
- Cálculos com `Decimal`, sem arredondar cada mensalidade intermediária.
- Valores de saída em strings com duas casas decimais, arredondamento `ROUND_HALF_UP`.
- Carteira vazia é aceita e produz totais zero.
- Projeção entre 1 e 60 meses, com valores constantes.
- IDs desconhecidos na simulação geram 422; IDs repetidos não duplicam a economia.
- O chamador é responsável por enviar apenas assinaturas ativas e converter moedas antes da chamada.

O serviço não altera contratos, não cancela assinaturas e não estima reajustes. A soma dos valores exibidos por categoria pode diferir em um centavo do total por arredondamento de exibição.

## Testes

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q
```

Cobertura de comportamento: mensal/anual, categorias, projeção, economia, carteira vazia, IDs inválidos, valores inválidos e arredondamento.

## Estrutura

```text
app/main.py         Rotas e cálculos
app/models.py       Contratos de entrada
tests/              Testes automatizados
requirements.txt    Dependências de execução
Dockerfile          Imagem do componente
```

Este serviço deve ser publicado em seu próprio repositório público no GitHub. Não há dependência de código da API principal; a comunicação usa o contrato HTTP documentado.
