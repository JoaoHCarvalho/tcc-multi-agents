from config import criar_modelo
from langchain_core.messages import SystemMessage, HumanMessage

from config import MODEL_NAME


class AgenteAvaliador:

    def __init__(self):
        self.modelo = criar_modelo()

        self.system_prompt = (
            "Você é um agente avaliador especializado em revisão crítica "
            "e avaliação de soluções. "
            "Sua função é examinar as respostas e propostas apresentadas, "
            "verificando sua coerência, clareza, completude e adequação "
            "aos requisitos da tarefa. "
            "Identifique erros, inconsistências, omissões e possíveis "
            "oportunidades de melhoria. "
            "Avalie se as conclusões são sustentadas pelas informações "
            "disponíveis e se os requisitos solicitados foram atendidos. "
            "Apresente observações objetivas e recomendações justificadas "
            "para melhorar a qualidade da solução. "
            "Não considere uma resposta correta apenas por ter sido "
            "produzida por outro agente."
            "A reposta deve ser em português brasileiro."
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