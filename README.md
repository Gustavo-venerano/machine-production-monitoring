# Machine Production Monitoring

Dashboard demonstrativo de monitoramento de produção industrial, inspirado em uma experiência prática de desenvolvimento de um painel de acompanhamento de máquinas.

> **Aviso:** este repositório utiliza exclusivamente dados fictícios. Não contém dados, códigos, planilhas, nomes de máquinas ou informações internas da Wheaton ou de qualquer outro empregador.

## Contexto

Em uma experiência profissional anterior, participei de um projeto em equipe no qual os apontamentos de produção eram realizados no PCFactory Management View e disponibilizados automaticamente em uma planilha Excel. Minha responsabilidade era desenvolver a parte de programação em Python para ler e processar esses dados e alimentar o painel de produção.

O painel original permitia acompanhar informações como:
- máquinas monitoradas e seus status;
- produto em fabricação;
- tempo no status atual e tempo acumulado;
- quantidade de peças;
- responsável e data/hora do apontamento;
- histórico e distribuição por máquina.

O código original não está disponível. Portanto, este repositório é uma **reconstrução demonstrativa independente**, com dados sintéticos, criada para demonstrar conceitos semelhantes sem reproduzir sistemas ou informações proprietárias.

## Funcionalidades da demonstração

- Indicadores gerais de máquinas, produção, peças e horas.
- Filtros por status e busca por máquina/produto.
- Gráfico de distribuição das máquinas por status.
- Gráfico de peças produzidas por máquina.
- Cartões individuais de monitoramento.
- Tabela com os dados utilizados pelo dashboard.

## Tecnologias

- Python
- Pandas
- Streamlit
- Plotly

## Como executar

1. Clone o repositório:
   ```bash
   git clone https://github.com/SEU-USUARIO/machine-production-monitoring.git
   cd machine-production-monitoring
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   ```

   Windows:
   ```bash
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Inicie o dashboard:
   ```bash
   streamlit run app.py
   ```

## Estrutura

```text
machine-production-monitoring/
├── app.py
├── data/
│   └── machines.csv
├── requirements.txt
├── .gitignore
└── README.md
```

## Dados

O arquivo `data/machines.csv` contém registros fictícios para demonstração. Os campos incluem identificador da máquina, produto, status, quantidade produzida, horas de produção, horas em outros status, operador fictício e data/hora do último apontamento.

## Próximas melhorias

- Importação de planilhas Excel fornecidas pelo usuário.
- Validação de dados e tratamento de registros inconsistentes.
- Histórico de produção por período.
- Exportação de relatórios.
- Testes automatizados.

## Autor

**Gustavo Venerano**  
Computer Engineering Student | Python | Software Development | Artificial Intelligence
