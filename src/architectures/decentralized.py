import time

from agents.pesquisador import criar_agente_pesquisador
from agents.analista import criar_agente_analista
from agents.avaliador import criar_agente_avaliador

from metrics.collector import MetricCollector

from langchain_google_genai.chat_models import GoogleAPIError


class ArquiteturaDescentralizada:

    def __init__(self):

        self.pesquisador = criar_agente_pesquisador()
        self.analista = criar_agente_analista()
        self.avaliador = criar_agente_avaliador()

    # ==========================================
    # CONVERSÃO DA RESPOSTA
    # ==========================================

    def extrair_texto_resposta(self, content):

        if isinstance(content, str):
            return content

        if isinstance(content, list):

            textos = []

            for bloco in content:

                if isinstance(bloco, dict):

                    texto = bloco.get("text")

                    if texto:
                        textos.append(texto)

                elif isinstance(bloco, str):
                    textos.append(bloco)

            return "\n".join(textos)

        return str(content)

    # ==========================================
    # EXECUÇÃO DE UM AGENTE
    # ==========================================

    def executar_agente(
        self,
        agente,
        nome_agente,
        mensagem,
        collector,
        max_tentativas=4
    ):

        for tentativa in range(max_tentativas):

            try:

                resposta = agente.invoke(
                    mensagem
                )

                collector.register_llm_call(
                    agent_name=nome_agente,
                    usage_metadata=resposta.usage_metadata
                )

                return self.extrair_texto_resposta(
                    resposta.content
                )

            except GoogleAPIError:

                if tentativa == max_tentativas - 1:
                    raise

                espera = 5 * (tentativa + 1)

                print(
                    f"\nErro temporário no agente "
                    f"'{nome_agente}'. "
                    f"Nova tentativa em {espera}s..."
                )

                time.sleep(espera)

    # ==========================================
    # EXECUÇÃO DA ARQUITETURA
    # ==========================================

    def executar(self, tarefa):

        collector = MetricCollector(
            sample_interval=0.1
        )

        collector.start()

        try:

            # ======================================
            # RODADA 1
            # RESPOSTAS INDEPENDENTES
            # ======================================

            pesquisa_inicial = self.executar_agente(
                self.pesquisador,
                "pesquisador",
                f"""
Tarefa:

{tarefa}

Analise a tarefa de forma independente,
de acordo com seu papel de Pesquisador.

Identifique e organize informações importantes
para a resolução do problema.

Neste momento, produza sua própria contribuição
sem considerar respostas de outros agentes.
""",
                collector
            )

            analise_inicial = self.executar_agente(
                self.analista,
                "analista",
                f"""
Tarefa:

{tarefa}

Analise a tarefa de forma independente,
de acordo com seu papel de Analista.

Avalie o problema, considere possíveis
alternativas e proponha uma solução.

Neste momento, produza sua própria contribuição
sem considerar respostas de outros agentes.
""",
                collector
            )

            avaliacao_inicial = self.executar_agente(
                self.avaliador,
                "avaliador",
                f"""
Tarefa:

{tarefa}

Analise a tarefa de forma independente,
de acordo com seu papel de Avaliador.

Identifique riscos, limitações,
inconsistências e critérios relevantes.

Neste momento, produza sua própria contribuição
sem considerar respostas de outros agentes.
""",
                collector
            )

            # ======================================
            # RODADA 2
            # GRAPH-MESH / PEER-TO-PEER
            # ======================================

            # --------------------------------------
            # Analista -> Pesquisador
            # Avaliador -> Pesquisador
            # --------------------------------------

            collector.register_message(
                "analista",
                "pesquisador"
            )

            collector.register_message(
                "avaliador",
                "pesquisador"
            )

            pesquisa_revisada = self.executar_agente(
                self.pesquisador,
                "pesquisador",
                f"""
Tarefa original:

{tarefa}

Sua contribuição inicial:

{pesquisa_inicial}

Contribuição recebida diretamente do Analista:

{analise_inicial}

Contribuição recebida diretamente do Avaliador:

{avaliacao_inicial}

Considere as contribuições dos dois outros
agentes e revise sua própria resposta.

Mantenha informações úteis, corrija possíveis
problemas e produza uma contribuição revisada.
""",
                collector
            )

            # --------------------------------------
            # Pesquisador -> Analista
            # Avaliador -> Analista
            # --------------------------------------

            collector.register_message(
                "pesquisador",
                "analista"
            )

            collector.register_message(
                "avaliador",
                "analista"
            )

            analise_revisada = self.executar_agente(
                self.analista,
                "analista",
                f"""
Tarefa original:

{tarefa}

Sua contribuição inicial:

{analise_inicial}

Contribuição recebida diretamente do Pesquisador:

{pesquisa_inicial}

Contribuição recebida diretamente do Avaliador:

{avaliacao_inicial}

Considere as contribuições dos dois outros
agentes e revise sua própria solução.

Busque produzir uma resposta mais completa,
coerente e adequada à tarefa.
""",
                collector
            )

            # --------------------------------------
            # Pesquisador -> Avaliador
            # Analista -> Avaliador
            # --------------------------------------

            collector.register_message(
                "pesquisador",
                "avaliador"
            )

            collector.register_message(
                "analista",
                "avaliador"
            )

            avaliacao_revisada = self.executar_agente(
                self.avaliador,
                "avaliador",
                f"""
Tarefa original:

{tarefa}

Sua contribuição inicial:

{avaliacao_inicial}

Contribuição recebida diretamente do Pesquisador:

{pesquisa_inicial}

Contribuição recebida diretamente do Analista:

{analise_inicial}

Considere as contribuições recebidas dos dois
outros agentes.

Revise sua avaliação e produza uma resposta
consolidada para a tarefa original.

Você não atua como coordenador dos demais
agentes. Sua função nesta etapa é somente
apresentar a saída final com base nas informações
que recebeu diretamente de seus pares.
""",
                collector
            )

        finally:

            collector.finish()

        return {

            # Primeira rodada
            "pesquisa_inicial":
                pesquisa_inicial,

            "analise_inicial":
                analise_inicial,

            "avaliacao_inicial":
                avaliacao_inicial,

            # Segunda rodada
            "pesquisa_revisada":
                pesquisa_revisada,

            "analise_revisada":
                analise_revisada,

            "avaliacao_revisada":
                avaliacao_revisada,

            # Saída do sistema
            "resposta_final":
                avaliacao_revisada,

            # Métricas
            "metricas":
                collector.get_results()
        }