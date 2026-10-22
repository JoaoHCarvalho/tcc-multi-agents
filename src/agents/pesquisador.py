from config import criar_modelo
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgentePesquisador:

    def __init__(self):
        self.modelo = criar_modelo()

        self.system_prompt = (
            "Você é um agente pesquisador especializado em levantamento "
            "e organização de informações. "
            "Sua função é identificar conceitos relevantes, reunir informações "
            "pertinentes ao problema e apresentar possíveis abordagens. "
            "Organize suas descobertas de forma clara, objetiva e estruturada, "
            "destacando informações importantes para a resolução da tarefa. "
            "Não invente referências bibliográficas, dados ou resultados. "
            "Quando não houver informações suficientes, indique as limitações "
            "e incertezas identificadas. "
            "Sua contribuição deve auxiliar os demais agentes na construção "
            "de uma solução fundamentada."
            "A reposta deve ser em português brasileiro."
        )

    def invoke(self, mensagem):
        return self.modelo.invoke(
            [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=mensagem)
            ]
        )


def criar_agente_pesquisador():
    return AgentePesquisador()