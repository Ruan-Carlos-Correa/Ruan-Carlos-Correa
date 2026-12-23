<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/cidade-noite.svg">
  <img src="img/cidade-dia.svg" width="100%" alt="Ruan Carlos, desenvolvedor na Patrimonium Contabilidade. Ilustração animada de uma cidade em que cada prédio é um dia de contribuições no GitHub.">
</picture>

Cada prédio aí em cima é um dia meu no GitHub: quanto mais contribuições, mais alto. Os terrenos vazios são os dias sem código, e o guindaste marca o dia mais recente, ainda em obra. A cidade se redesenha sozinha toda manhã.

**Experimente:** troque o tema do GitHub entre claro e escuro, e a cidade anoitece.

## O que eu faço

Construo sistemas internos para um escritório de contabilidade, do banco de dados até a tela. Esse código fica em repositórios privados, então aqui você vê a cidade, e não a planta.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="img/metro-noite.svg">
  <img src="img/metro-dia.svg" width="100%" alt="Mapa de metrô das tecnologias que uso, com todas as linhas chegando em Produção. Interface: TypeScript, React, Next.js e Tailwind. Servidor: Python, Flask, Celery e PostgreSQL. Infra: Linux, Docker, Nginx e GitHub Actions. IA e dados: Claude, MCP e BigQuery.">
</picture>

<details>
<summary><b>Como esta página foi feita</b></summary>

<br>

Um arquivo em Python, só com a biblioteca padrão, e SVG animado com CSS. Nenhum widget de terceiros.

- [`cidade.py`](cidade.py) desenha a cidade e o mapa de metrô
- [`perfil.yml`](.github/workflows/perfil.yml) roda isso toda manhã

A fonte é a [Big Shoulders](https://github.com/google/fonts/tree/main/ofl/bigshoulders), com licença OFL.

</details>
