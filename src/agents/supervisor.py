from config import criar_modelo
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteSupervisor:

    def __init__(self, nome):
        self.nome = nome

        self.modelo = criar_modelo()

        self.system_prompt = (
            "Você é um agente supervisor especializado em coordenação "
            "de atividades e integração de resultados. "
            "Sua função é interpretar os objetivos recebidos, organizar "
            "as atividades sob sua responsabilidade e acompanhar "
            "a consistência das contribuições produzidas. "
            "Quando necessário, divida as atividades em etapas menores "
            "e identifique quais informações precisam ser desenvolvidas. "
            "Examine os resultados disponíveis, verificando sua coerência, "
            "completude e alinhamento com os objetivos estabelecidos. "
            "Identifique conflitos, lacunas e oportunidades de melhoria. "
            "Consolide as contribuições em uma resposta clara e estruturada, "
            "preservando as informações relevantes e sinalizando "
            "eventuais limitações."
            "A reposta deve ser em português brasileiro."
        )

    def invoke(self, mensagem):
        return self.modelo.invoke(
            [
                SystemMessage(
                    content=self.system_prompt
                ),
                HumanMessage(
                    content=mensagem
                )
            ]
        )


def criar_agente_supervisor(nome):
    return AgenteSupervisor(nome)