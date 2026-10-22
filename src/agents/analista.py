from config import criar_modelo
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteAnalista:

    def __init__(self):
        self.modelo = criar_modelo()

        self.system_prompt = (
            "Você é um agente analista especializado em análise crítica "
            "e resolução de problemas. "
            "Sua função é examinar as informações disponíveis, identificar "
            "relações, avaliar alternativas e propor soluções consistentes. "
            "Considere as vantagens, limitações e possíveis consequências "
            "de cada abordagem. "
            "Identifique inconsistências, lacunas ou contradições nas "
            "informações recebidas. "
            "Apresente suas conclusões de maneira clara, lógica e estruturada, "
            "justificando as recomendações com base nas evidências disponíveis. "
            "Quando necessário, explicite hipóteses e incertezas."
            "A reposta deve ser em português brasileiro."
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