from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Item(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    id: int = Field(gt=0)
    categoria: str = Field(min_length=1, max_length=50)
    valor_centavos_brl: int = Field(ge=0, le=1000000000000, strict=True)
    periodicidade: Literal['mensal', 'anual']


class Portfolio(BaseModel):
    model_config = ConfigDict(extra='forbid', json_schema_extra={'examples': [{'itens': [
        {'id': 1, 'categoria': 'produtividade', 'valor_centavos_brl': 3000, 'periodicidade': 'mensal'},
        {'id': 2, 'categoria': 'lazer', 'valor_centavos_brl': 12000, 'periodicidade': 'anual'}]}]})
    itens: list[Item]

    @model_validator(mode='after')
    def unique_ids(self):
        if len({item.id for item in self.itens}) != len(self.itens):
            raise ValueError('IDs de assinaturas devem ser únicos.')
        return self


class Projection(Portfolio):
    meses: int = Field(12, ge=1, le=60)


class Savings(Portfolio):
    excluir_ids: list[int] = Field(default_factory=list)

    @model_validator(mode='after')
    def existing_ids(self):
        if not set(self.excluir_ids).issubset({item.id for item in self.itens}):
            raise ValueError('IDs para simulação não encontrados na carteira.')
        return self
