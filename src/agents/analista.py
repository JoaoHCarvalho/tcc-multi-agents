from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteAnalista:

    def __init__(self):
        self.modelo = ChatGoogleGenerativeAI(
            model=MODEL_NAME
        )

        self.system_prompt = (
            "Você é o agente analista. "
            "Sua função é analisar o problema, comparar alternativas "
            "e propor uma solução consistente. "
            "Você deve responder apenas ao coordenador central."
        )

    def invoke(self, mensagem):
        return self.modelo.invoke(
            [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=mensagem)
            ]
        )


def criar_agente_analista():
    return AgenteAnalista()