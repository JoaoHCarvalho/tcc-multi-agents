from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteCoordenador:

    def __init__(self):
        self.modelo = ChatGoogleGenerativeAI(
            model=MODEL_NAME
        )

        self.system_prompt = (
            "Você é um agente coordenador de um sistema multi-agente. "
            "Sua função é compreender a tarefa global, planejar sua resolução, "
            "delegar responsabilidades conforme a estrutura de comunicação "
            "definida e consolidar as contribuições recebidas em uma "
            "resposta final."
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


def criar_agente_coordenador():
    return AgenteCoordenador()