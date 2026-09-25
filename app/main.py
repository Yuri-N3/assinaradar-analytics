from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from fastapi import FastAPI

from .models import Portfolio, Projection, Savings

app = FastAPI(title='AssinaRadar | Análise de gastos', version='1.0.0',
              description='Serviço independente e sem estado. Recebe valores já convertidos em centavos BRL. '
                          'Rateia assinaturas anuais por 12 e arredonda somente o resultado final.')


def monthly(item):
    return Decimal(item.valor_centavos_brl) / (12 if item.periodicidade == 'anual' else 1)


def amount(cents):
    return format((Decimal(cents) / 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), '.2f')


@app.get('/health', include_in_schema=False)
def health():
    return {'status': 'ok'}


@app.post('/resumo', summary='Calcular custo mensal equivalente e anual', tags=['Cálculos'])
def summary(portfolio: Portfolio):
    total = sum((monthly(item) for item in portfolio.itens), Decimal(0))
    return {'moeda': 'BRL', 'quantidade': len(portfolio.itens), 'mensal': amount(total), 'anual': amount(total * 12)}


@app.post('/categorias', summary='Agrupar gastos por categoria', tags=['Cálculos'])
def categories(portfolio: Portfolio):
    groups = defaultdict(Decimal)
    for item in portfolio.itens:
        groups[item.categoria.casefold()] += monthly(item)
    total = sum(groups.values(), Decimal(0))
    return {'moeda': 'BRL', 'categorias': [
        {'categoria': key, 'mensal': amount(value),
         'percentual': format((value / total * 100 if total else Decimal(0)).quantize(Decimal('0.01')), '.2f')}
        for key, value in sorted(groups.items(), key=lambda pair: (-pair[1], pair[0]))]}


@app.post('/projecao', summary='Projetar custo acumulado de 1 a 60 meses', tags=['Cálculos'])
def projection(portfolio: Projection):
    total = sum((monthly(item) for item in portfolio.itens), Decimal(0))
    return {'moeda': 'BRL', 'meses': portfolio.meses, 'total': amount(total * portfolio.meses),
            'serie': [{'mes': i, 'acumulado': amount(total * i)} for i in range(1, portfolio.meses + 1)]}


@app.post('/economia', summary='Simular economia ao retirar assinaturas', tags=['Cálculos'])
def savings(portfolio: Savings):
    total = sum((monthly(item) for item in portfolio.itens), Decimal(0))
    saved = sum((monthly(item) for item in portfolio.itens if item.id in portfolio.excluir_ids), Decimal(0))
    return {'moeda': 'BRL', 'economia_mensal': amount(saved), 'economia_anual': amount(saved * 12),
            'novo_mensal': amount(total - saved)}
