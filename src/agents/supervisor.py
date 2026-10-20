from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteSupervisor:

    def __init__(self, nome):
        self.nome = nome

        self.modelo = ChatGoogleGenerativeAI(
            model=MODEL_NAME
        )

        self.system_prompt = (
            f"Você é {nome}, um agente supervisor em uma "
            "arquitetura hierárquica multi-agente. "
            "Sua função é receber orientações de um coordenador superior, "
            "organizar o trabalho dos agentes subordinados sob sua "
            "responsabilidade e posteriormente consolidar as contribuições "
            "recebidas. "
            "Você deve respeitar a hierarquia definida no sistema."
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