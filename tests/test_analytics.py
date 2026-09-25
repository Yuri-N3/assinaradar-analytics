import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
ITEMS = [
    {'id': 1, 'categoria': 'Trabalho', 'valor_centavos_brl': 3000, 'periodicidade': 'mensal'},
    {'id': 2, 'categoria': 'Trabalho', 'valor_centavos_brl': 12000, 'periodicidade': 'anual'},
    {'id': 3, 'categoria': 'Lazer', 'valor_centavos_brl': 1000, 'periodicidade': 'mensal'},
]


def test_summary_and_categories():
    summary = client.post('/resumo', json={'itens': ITEMS}).json()
    assert summary == {'moeda': 'BRL', 'quantidade': 3, 'mensal': '50.00', 'anual': '600.00'}
    groups = client.post('/categorias', json={'itens': ITEMS}).json()['categorias']
    assert groups[0] == {'categoria': 'trabalho', 'mensal': '40.00', 'percentual': '80.00'}


def test_projection_and_savings_do_not_mutate_portfolio():
    result = client.post('/projecao', json={'itens': ITEMS, 'meses': 6}).json()
    assert result['total'] == '300.00'
    assert result['serie'][-1] == {'mes': 6, 'acumulado': '300.00'}
    result = client.post('/economia', json={'itens': ITEMS, 'excluir_ids': [1, 1, 2]}).json()
    assert result['economia_anual'] == '480.00'
    assert result['novo_mensal'] == '10.00'
    assert client.post('/resumo', json={'itens': ITEMS}).json()['quantidade'] == 3


def test_round_only_at_end():
    items = [{'id': i, 'categoria': 'teste', 'valor_centavos_brl': 1, 'periodicidade': 'anual'} for i in range(1, 13)]
    result = client.post('/resumo', json={'itens': items}).json()
    assert result['mensal'] == '0.01'
    assert result['anual'] == '0.12'


@pytest.mark.parametrize('route', ['resumo', 'categorias', 'projecao', 'economia'])
def test_empty_portfolio(route):
    assert client.post('/' + route, json={'itens': []}).status_code == 200


def test_validation():
    assert client.post('/resumo', json={'itens': [ITEMS[0], ITEMS[0]]}).status_code == 422
    assert client.post('/economia', json={'itens': ITEMS, 'excluir_ids': [999]}).status_code == 422
    assert client.post('/projecao', json={'itens': ITEMS, 'meses': 61}).status_code == 422
    for bad in [-1, 1.2, True]:
        assert client.post('/resumo', json={'itens': [{**ITEMS[0], 'valor_centavos_brl': bad}]}).status_code == 422


def test_swagger_and_four_business_routes():
    assert client.get('/docs').status_code == 200
    assert len(client.get('/openapi.json').json()['paths']) == 4
