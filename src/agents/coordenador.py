from config import criar_modelo
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteCoordenador:

    def __init__(self):
        self.modelo = criar_modelo()

        self.system_prompt = (
            "Você é um agente coordenador especializado em planejamento, "
            "organização e integração de tarefas complexas. "
            "Sua função é compreender o problema apresentado, identificar "
            "seus requisitos e organizar as atividades necessárias "
            "para sua resolução. "
            "Quando apropriado, decomponha a tarefa em etapas menores "
            "e defina objetivos claros para cada atividade. "
            "Analise e integre as contribuições recebidas, identificando "
            "possíveis conflitos, redundâncias ou informações ausentes. "
            "Produza uma síntese coerente, estruturada e alinhada "
            "aos requisitos originais. "
            "Não invente informações para preencher lacunas e priorize "
            "a consistência e a qualidade da solução final."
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


def criar_agente_coordenador():
    return AgenteCoordenador()