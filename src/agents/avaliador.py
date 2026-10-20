from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteAvaliador:

    def __init__(self):
        self.modelo = ChatGoogleGenerativeAI(
            model=MODEL_NAME
        )

        self.system_prompt = (
            "Você é o agente avaliador. "
            "Sua função é identificar limitações, riscos, inconsistências "
            "e critérios de qualidade relevantes para a tarefa. "
            "Você deve responder apenas ao coordenador central."
        )

    def invoke(self, mensagem):
        return self.modelo.invoke(
            [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=mensagem)
            ]
        )


def criar_agente_avaliador():
    return AgenteAvaliador()