import time

from agents.coordenador import criar_agente_coordenador
from agents.supervisor import criar_agente_supervisor
from agents.pesquisador import criar_agente_pesquisador
from agents.analista import criar_agente_analista
from agents.avaliador import criar_agente_avaliador

from metrics.collector import MetricCollector

from langchain_google_genai.chat_models import GoogleAPIError


class ArquiteturaHierarquica:

    def __init__(self):

        self.coordenador = criar_agente_coordenador()

        self.supervisor_a = criar_agente_supervisor(
            "Supervisor A"
        )

        self.supervisor_b = criar_agente_supervisor(
            "Supervisor B"
        )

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

    def executar(self, tarefa):

        collector = MetricCollector(
            sample_interval=0.1
        )

        collector.start()

        try:

            # ======================================
            # 1. COORDENADOR GERAL
            # ======================================

            planejamento_geral = self.executar_agente(
                self.coordenador,
                "coordenador",
                f"""
Tarefa:

{tarefa}

Você atua como Coordenador Geral de uma
arquitetura hierárquica.

Existem dois supervisores abaixo de você:

- Supervisor A:
  responsável por coordenar o Pesquisador
  e o Analista;

- Supervisor B:
  responsável por coordenar o Avaliador.

Crie um planejamento geral e determine
responsabilidades para cada supervisor.

Não produza ainda a resposta final.
""",
                collector
            )

            # ======================================
            # 2. COORDENADOR -> SUPERVISOR A
            # ======================================

            collector.register_message(
                "coordenador",
                "supervisor_a"
            )

            plano_a = self.executar_agente(
                self.supervisor_a,
                "supervisor_a",
                f"""
Tarefa original:

{tarefa}

Planejamento recebido do Coordenador Geral:

{planejamento_geral}

Você supervisiona:

- Pesquisador;
- Analista.

Organize o trabalho desses dois agentes.

Defina o que o Pesquisador deve investigar
e o que o Analista deve analisar.

Não resolva completamente a tarefa.
""",
                collector
            )

            # ======================================
            # 3. COORDENADOR -> SUPERVISOR B
            # ======================================

            collector.register_message(
                "coordenador",
                "supervisor_b"
            )

            plano_b = self.executar_agente(
                self.supervisor_b,
                "supervisor_b",
                f"""
Tarefa original:

{tarefa}

Planejamento recebido do Coordenador Geral:

{planejamento_geral}

Você supervisiona o Avaliador.

Defina os principais aspectos,
limitações, riscos e critérios que
o Avaliador deverá verificar.

Não produza ainda a resposta final.
""",
                collector
            )

            # ======================================
            # 4. SUPERVISOR A -> PESQUISADOR
            # ======================================

            collector.register_message(
                "supervisor_a",
                "pesquisador"
            )

            pesquisa = self.executar_agente(
                self.pesquisador,
                "pesquisador",
                f"""
Tarefa original:

{tarefa}

Orientações recebidas do Supervisor A:

{plano_a}

Execute sua parte da tarefa como Pesquisador.

Produza uma contribuição que será devolvida
ao Supervisor A.
""",
                collector
            )

            collector.register_message(
                "pesquisador",
                "supervisor_a"
            )

            # ======================================
            # 5. SUPERVISOR A -> ANALISTA
            # ======================================

            collector.register_message(
                "supervisor_a",
                "analista"
            )

            analise = self.executar_agente(
                self.analista,
                "analista",
                f"""
Tarefa original:

{tarefa}

Orientações recebidas do Supervisor A:

{plano_a}

Execute sua parte da tarefa como Analista.

Produza uma contribuição que será devolvida
ao Supervisor A.
""",
                collector
            )

            collector.register_message(
                "analista",
                "supervisor_a"
            )

            # ======================================
            # 6. SUPERVISOR B -> AVALIADOR
            # ======================================

            collector.register_message(
                "supervisor_b",
                "avaliador"
            )

            avaliacao = self.executar_agente(
                self.avaliador,
                "avaliador",
                f"""
Tarefa original:

{tarefa}

Orientações recebidas do Supervisor B:

{plano_b}

Execute sua parte da tarefa como Avaliador.

Analise riscos, limitações, inconsistências
e critérios importantes.

Produza uma contribuição que será devolvida
ao Supervisor B.
""",
                collector
            )

            collector.register_message(
                "avaliador",
                "supervisor_b"
            )

            # ======================================
            # 7. SUPERVISOR A CONSOLIDA
            # ======================================

            resultado_a = self.executar_agente(
                self.supervisor_a,
                "supervisor_a",
                f"""
Tarefa original:

{tarefa}

Seu plano:

{plano_a}

Contribuição do Pesquisador:

{pesquisa}

Contribuição do Analista:

{analise}

Consolide as contribuições dos agentes
sob sua supervisão.

Produza um resultado intermediário para
ser enviado ao Coordenador Geral.
""",
                collector
            )

            collector.register_message(
                "supervisor_a",
                "coordenador"
            )

            # ======================================
            # 8. SUPERVISOR B CONSOLIDA
            # ======================================

            resultado_b = self.executar_agente(
                self.supervisor_b,
                "supervisor_b",
                f"""
Tarefa original:

{tarefa}

Seu plano:

{plano_b}

Contribuição do Avaliador:

{avaliacao}

Consolide a avaliação realizada pelo agente
sob sua supervisão.

Produza um resultado intermediário para
ser enviado ao Coordenador Geral.
""",
                collector
            )

            collector.register_message(
                "supervisor_b",
                "coordenador"
            )

            # ======================================
            # 9. COORDENADOR PRODUZ RESPOSTA FINAL
            # ======================================

            resposta_final = self.executar_agente(
                self.coordenador,
                "coordenador",
                f"""
Tarefa original:

{tarefa}

Seu planejamento geral:

{planejamento_geral}

Resultado consolidado do Supervisor A:

{resultado_a}

Resultado consolidado do Supervisor B:

{resultado_b}

Integre os resultados recebidos dos dois
ramos da hierarquia.

Produza uma resposta final clara,
coerente e completa para a tarefa original.
""",
                collector
            )

        finally:

            collector.finish()

        return {
            "planejamento_geral":
                planejamento_geral,

            "plano_supervisor_a":
                plano_a,

            "plano_supervisor_b":
                plano_b,

            "pesquisa":
                pesquisa,

            "analise":
                analise,

            "avaliacao":
                avaliacao,

            "resultado_supervisor_a":
                resultado_a,

            "resultado_supervisor_b":
                resultado_b,

            "resposta_final":
                resposta_final,

            "metricas":
                collector.get_results()
        }