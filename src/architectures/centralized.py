import time

from agents.coordenador import criar_agente_coordenador
from agents.pesquisador import criar_agente_pesquisador
from agents.analista import criar_agente_analista
from agents.avaliador import criar_agente_avaliador

from metrics.collector import MetricCollector

from langchain_google_genai.chat_models import GoogleAPIError


class ArquiteturaCentralizada:

    def __init__(self):
        self.coordenador = criar_agente_coordenador()
        self.pesquisador = criar_agente_pesquisador()
        self.analista = criar_agente_analista()
        self.avaliador = criar_agente_avaliador()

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
                resposta = agente.invoke(mensagem)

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

    def executar(self, tarefa):

        collector = MetricCollector(
            sample_interval=0.1
        )

        collector.start()

        try:

            # ======================================
            # 1. COORDENADOR PLANEJA
            # ======================================

            planejamento = self.executar_agente(
                self.coordenador,
                "coordenador",
                f"""
Tarefa:

{tarefa}

Planeje a resolução da tarefa.

Defina uma orientação específica para:

1. Pesquisador;
2. Analista;
3. Avaliador.

Não resolva a tarefa ainda.

Seu objetivo nesta etapa é apenas organizar
e distribuir o trabalho.
""",
                collector
            )

            # ======================================
            # 2. COORDENADOR -> PESQUISADOR
            # ======================================

            collector.register_message(
                "coordenador",
                "pesquisador"
            )

            pesquisa = self.executar_agente(
                self.pesquisador,
                "pesquisador",
                f"""
Tarefa original:

{tarefa}

Planejamento do Coordenador:

{planejamento}

Execute a parte da tarefa destinada ao Pesquisador.

Produza uma contribuição que será devolvida
ao Coordenador Central.
""",
                collector
            )

            collector.register_message(
                "pesquisador",
                "coordenador"
            )

            # ======================================
            # 3. COORDENADOR -> ANALISTA
            # ======================================

            collector.register_message(
                "coordenador",
                "analista"
            )

            analise = self.executar_agente(
                self.analista,
                "analista",
                f"""
Tarefa original:

{tarefa}

Planejamento do Coordenador:

{planejamento}

Execute a parte da tarefa destinada ao Analista.

Produza uma contribuição que será devolvida
ao Coordenador Central.
""",
                collector
            )

            collector.register_message(
                "analista",
                "coordenador"
            )

            # ======================================
            # 4. COORDENADOR -> AVALIADOR
            # ======================================

            collector.register_message(
                "coordenador",
                "avaliador"
            )

            avaliacao = self.executar_agente(
                self.avaliador,
                "avaliador",
                f"""
Tarefa original:

{tarefa}

Planejamento do Coordenador:

{planejamento}

Execute a parte da tarefa destinada ao Avaliador.

Analise possíveis limitações, riscos,
inconsistências e critérios importantes.

Produza uma contribuição que será devolvida
ao Coordenador Central.
""",
                collector
            )

            collector.register_message(
                "avaliador",
                "coordenador"
            )

            # ======================================
            # 5. COORDENADOR CONSOLIDA
            # ======================================

            resposta_final = self.executar_agente(
                self.coordenador,
                "coordenador",
                f"""
Tarefa original:

{tarefa}

Seu planejamento inicial:

{planejamento}

Contribuição do Pesquisador:

{pesquisa}

Contribuição do Analista:

{analise}

Contribuição do Avaliador:

{avaliacao}

Integre as três contribuições.

Produza uma resposta final clara,
coerente e completa para a tarefa.
""",
                collector
            )

        finally:
            collector.finish()

        return {
            "planejamento": planejamento,
            "pesquisa": pesquisa,
            "analise": analise,
            "avaliacao": avaliacao,
            "resposta_final": resposta_final,
            "metricas": collector.get_results()
        }