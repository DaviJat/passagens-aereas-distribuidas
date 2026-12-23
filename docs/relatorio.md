# Implementação de Sistema para Venda de Trechos Distribuídos entre Companhias Aéreas

** Davi Jatobá Galdino, Gabriel Sena Barbosa **

Universidade Estadual de Feira de Santana (UEFS)
Av. Transnordestina, s/n, Novo Horizonte - BA, 44036-900

ddavijatoba33@gmail.com, gabriel.sena.barbosa@gmail.com

> Relatório revisado em dezembro de 2026 para corresponder à versão final do código, de novembro de 2024.

## 1. Introdução

O setor de aviação de baixo custo (LCCs) tem experimentado uma demanda crescente por sistemas de reservas que ofereçam uma experiência integrada e possibilitem o compartilhamento de trechos entre diferentes companhias. No entanto, a estrutura atual, onde cada companhia aérea opera um servidor centralizado próprio para vendas, dificulta a reserva de passagens que envolvam mais de uma empresa, tornando o processo fragmentado e menos acessível para o cliente.

Para resolver esse problema, este projeto propõe uma solução descentralizada que permite a comunicação entre os servidores das companhias aéreas conveniadas, facilitando a consulta de rotas com trechos de diferentes empresas. A solução foi desenvolvida utilizando uma API REST, implementada em Python com o framework Flask, e integra três servidores que se comunicam entre si. A primeira versão tratava os conflitos de reserva com base no algoritmo de Lamport. Na versão final, cada servidor controla os próprios trechos com bloqueios (*locks*) por trecho.

Este relatório aborda o desenvolvimento do sistema, destacando as decisões de projeto, as funcionalidades implementadas e os testes realizados para validar a solução. A proposta é fornecer uma experiência de compra eficiente e simplificada aos clientes, permitindo-lhes consultar, em um só lugar, os trechos de diferentes companhias.

## 2. Metodologia Utilizada

### 2.1 Arquitetura RESTful
O sistema foi implementado com uma arquitetura RESTful, conforme exigido no enunciado do problema, para garantir a comunicação entre os servidores das companhias aéreas de forma interoperável e segura. O uso do padrão REST é adequado para sistemas distribuídos como este devido à sua capacidade de facilitar transmissões de dados stateless (sem estado), o que permite que cada requisição seja autossuficiente e contenha todas as informações necessárias para ser processada, reduzindo a necessidade de manutenções complexas de sessão.
Consulta de Trechos: Cada servidor expõe um endpoint para consultar os trechos de viagens disponíveis. Esse endpoint é configurado para aceitar parâmetros de origem e destino, retornando uma lista dos trechos possíveis entre essas localidades. Para ampliar as possibilidades de conexão entre as rotas, o sistema também consulta trechos em servidores conveniados.
Compra de Passagem: O endpoint de compra permite que o cliente selecione e reserve um trecho disponível, desde que ele ainda possua passagens. Durante a compra, o servidor bloqueia o trecho e o libera ao final da operação.
Atualização de Estado: Sempre que uma compra é realizada, o servidor responsável pelo trecho diminui a quantidade de passagens e salva o novo estado em arquivo.

### 2.2 Controle de Concorrência
A primeira versão do sistema seguia a ideia do Algoritmo de Lamport: cada servidor mantinha um relógio lógico e uma fila de requisições de compra, ordenada pelos timestamps, e avisava os demais servidores ao iniciar e ao concluir uma compra. Na versão final, esse mecanismo foi substituído por uma solução mais simples, em que cada servidor é o único responsável pelos próprios trechos. As variáveis do relógio e da fila ainda aparecem no código, mas não são usadas.
As principais etapas do controle de concorrência da versão final são:
Encaminhamento: O servidor que recebe a compra verifica a qual companhia o trecho pertence. Se for de outra, a requisição é encaminhada ao servidor responsável.
Verificação: O servidor responsável carrega os seus trechos e confere se ainda há passagens.
Bloqueio por trecho: Cada trecho tem um lock próprio. O servidor adquire os locks dos trechos da rota, diminui a quantidade de passagens, salva o arquivo e libera os locks.
Durante o projeto, também foi estudado o Token Ring, em que um token passa de servidor em servidor e só quem o possui pode acessar o recurso. Ele não foi adotado porque a perda do token ou a falha de um servidor poderia interromper as operações, e porque a inclusão de novos servidores exigiria adaptar a estrutura do anel.
Com o bloqueio local, não é preciso ordenar as compras entre os servidores, já que cada trecho é alterado apenas pelo servidor da sua companhia. Em contrapartida, a ordem de chegada das requisições não é registrada, e o sistema não garante a preferência de quem iniciou a compra primeiro.

### 2.3 Isolamento de Servidores com Docker
O projeto inclui um Dockerfile para cada servidor e um arquivo do Docker Compose, criados para isolar os ambientes e simular um sistema distribuído. Na versão final, porém, os servidores usam endereços locais fixos (`127.0.0.1`), próprios para a execução dos três processos na mesma máquina. Para a execução em contêineres, esses endereços e os caminhos dos arquivos precisam ser ajustados.

### 2.4 Principais Funcionalidades Implementadas
A seguir, detalhamos as funcionalidades implementadas no sistema, cada uma desempenhando um papel crucial na operação do sistema de reserva distribuído:
- **Consulta de Trechos:**
- - Endpoint /trechos: Cada servidor permite a consulta dos trechos disponíveis, retornando as rotas que atendem ao filtro de origem e destino especificado pelo cliente. A função fetch_trechos_from_servers() no código realiza a agregação dos trechos de todos os servidores conectados, permitindo que o sistema ofereça um itinerário completo, integrando as rotas disponíveis entre os servidores. A função create_graph() converte os trechos em um grafo direcionado, onde as rotas entre diferentes cidades são representadas por arestas. Esse grafo permite que a aplicação busque trajetos completos, compondo viagens com trechos de diferentes companhias.
- **Compra de Passagem:**
- - Endpoint /comprar: Se o trecho pertence a outra companhia, o servidor encaminha a requisição ao responsável. Caso contrário, verifica se há passagens, adquire o lock de cada trecho, diminui a quantidade disponível e salva o arquivo. Uma rota pode ter mais de um trecho, desde que todos sejam da mesma companhia.
- **Consulta de Disponibilidade:**
- - Endpoint /check_trecho_status: Informa se um trecho do servidor ainda possui passagens.
- **Liberação de Locks:**
- - Ao final de uma compra, ou em caso de erro, o próprio servidor libera os locks adquiridos, para que o trecho não fique bloqueado de forma permanente.

### 2.5 Estrutura de Testes
Um arquivo de teste teste_exclusao_mutua.py foi implementado para verificar o sistema com vários clientes. Na versão final, ele simula 500 clientes, que tentam comprar trechos sorteados entre os três servidores, com um intervalo de 0,05 segundo entre eles. O teste:
Inicia múltiplas threads representando clientes diferentes;
Cada thread realiza uma tentativa de compra de um trecho sorteado;
Registra os resultados, incluindo o número de compras bem-sucedidas, as falhas e o total por trecho.
Ao final, o teste compara o número de compras bem-sucedidas com o total de passagens disponíveis.

## 3. Discussão e Resultados

### 3.1 Resultados dos Testes
Na primeira versão, com 12 tentativas de compra para um trecho com 10 passagens, 10 foram concluídas e as demais foram recusadas quando as passagens se esgotaram. Na versão final, com 100 passagens por trecho, as 500 tentativas foram concluídas, sem ultrapassar o limite de nenhum trecho.
### 3.2 Casos de Erro e Tratamento de Conflitos
O sistema foi projetado para lidar com falhas nas reservas. Quando uma tentativa de compra não é concluída, seja por falta de passagens ou por outros motivos, o trecho é rapidamente liberado para que outros clientes possam tentar reservá-lo. Esse mecanismo assegura que falhas temporárias ou erros de transação não deixem o trecho bloqueado de forma permanente, o que permite uma experiência de uso estável e contínua para todos os clientes.
### 3.3 Desempenho e Escalabilidade
A arquitetura do sistema facilita a adição de novos servidores e permite que o sistema cresça conforme aumenta o número de companhias e de clientes. Como cada servidor cuida apenas dos próprios trechos, uma nova companhia precisa ser incluída somente na lista de endereços dos demais. O desempenho com um número maior de servidores não foi medido.
### 3.4 Limitações e Melhorias Futuras
A versão final possui as seguintes limitações:

- **Rotas com mais de uma companhia:** a busca mostra rotas que combinam trechos de empresas diferentes, mas a compra só é concluída quando todos os trechos são da mesma companhia. Nas rotas mistas, os servidores encaminham a requisição um ao outro sem concluir a operação.
- **Compras no mesmo instante:** a quantidade de passagens é lida antes da aquisição do lock. Por isso, requisições que chegam exatamente juntas podem ler o mesmo valor, e o limite do trecho pode ser ultrapassado.

Como melhorias futuras, a leitura deve ser feita com o trecho já bloqueado, e a compra de rotas mistas deve ser dividida entre os servidores responsáveis, com cancelamento caso um deles recuse.

Outro ponto a ser melhorado é a questão da latência, que pode ser percebida quando há um grande volume de requisições simultâneas ou quando os servidores estão geograficamente distantes. Como aprimoramento futuro, o sistema poderia incluir um monitoramento mais detalhado das transações e do uso do sistema, o que ajudaria na auditoria e facilitaria ajustes para reduzir possíveis atrasos. Esse tipo de otimização garantiria que o sistema permaneça ágil e confiável à medida que a demanda aumente.

## 4. Conclusão
### 4.1 Resumo dos Pontos Principais
Este projeto demonstrou a comunicação entre servidores de diferentes companhias aéreas por uma API REST, com a consulta integrada de trechos e o encaminhamento da compra ao servidor responsável. O controle de concorrência é feito em cada servidor, com um lock por trecho.

### 4.2 Validade da Solução
Os testes mostraram que o sistema atende a vários clientes e respeita o limite de passagens nas condições testadas. Para a aplicação em um ambiente real, ainda é necessário tratar as limitações descritas na seção 3.4.

### 4.3 Aprendizados em Programação e Redes
O desenvolvimento deste projeto proporcionou um aprendizado significativo sobre programação distribuída e redes, especialmente na integração de serviços independentes em um sistema coeso. O estudo do Algoritmo de Lamport e o seu uso na primeira versão ajudaram a compreender na prática a importância de técnicas de controle de concorrência em ambientes distribuídos, onde a ausência de um servidor central exige uma coordenação cuidadosa entre múltiplos nós. Além disso, o uso de contêineres Docker reforçou conhecimentos em deploy de aplicações e gestão de dependências, essenciais para sistemas escaláveis e isolados. A arquitetura RESTful possibilitou uma melhor compreensão dos desafios e vantagens da comunicação sem estado, permitindo que cada servidor funcione de forma independente, mas integrado com os demais.
A configuração dos servidores de forma distribuída também destacou a importância da estabilidade da rede e dos protocolos de comunicação. Compreender a maneira como os dados trafegam entre servidores e lidar com potenciais atrasos ou falhas de rede aumentou a familiaridade com redes de computadores e o impacto da latência em aplicações reais. Esse aprendizado prático forneceu uma visão aprofundada dos desafios comuns em sistemas distribuídos e da importância de uma boa arquitetura de rede para evitar gargalos e conflitos.

## 5. Referências
PYTHON Software Foundation. Python documentation: socket — Low-level networking interface. Disponível em: https://docs.python.org/3/library/socket.html. Acesso em: out. 2024.

Grinberg, M. Flask Documentation. Flask, Pallets Projects, https://flask.palletsprojects.com/en/latest/. Acesso em: out. 2024.

DOCKER INC. O que é Docker?. Disponível em: https://www.docker.com/what-docker. Acesso em: out. 2024.

FABRICIO VERONEZ. Docker do zero ao compose: Parte 01. Disponível em: https://www.youtube.com/watch?v=GkMJJkWRgBQ. Acesso em: out. 2024.

PYTHON Software Foundation. pickle — Python object serialization. Disponível em: https://docs.python.org/3/library/pickle.html. Acesso em: out. 2024.

RODRIGUES, Douglas. A Evolução da Internet: Desde os Primórdios até os Dias Atuais. YouTube, 28 out. 2023. Disponível em: https://www.youtube.com/watch?v=DaPHo_VFccg. Acesso em: nov. 2024.

RODRIGUES, Douglas. Inovações Tecnológicas: O Futuro das Comunicações Digitais. YouTube, 29 out. 2023. Disponível em: https://www.youtube.com/watch?v=EmcWq_DvqcA. Acesso em: nov. 2024.

FERNANDES, Luiz Gustavo Leão. Algoritmos Distribuídos. Pontifícia Universidade Católica do Rio Grande do Sul. Disponível em: https://www.inf.pucrs.br/gustavo/disciplinas/ppd/material/slides-algos_distr-novo.pdf. Acesso em: nov. 2024.
