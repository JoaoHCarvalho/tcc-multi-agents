import time
import threading
import psutil


class MetricCollector:

    def __init__(self, sample_interval=0.1):
        self.start_time = None
        self.end_time = None

        self.input_tokens = 0
        self.output_tokens = 0
        self.reasoning_tokens = 0
        self.total_tokens = 0

        self.llm_calls = 0
        self.messages_sent = 0

        # Mensagens por conexão
        self.message_log = []

        # Chamadas por agente
        self.agent_calls = {}

        # Tokens por agente
        self.agent_tokens = {}

        # Processo local
        self.process = psutil.Process()

        # CPU
        self.cpu_samples = []
        self.cpu_average = 0.0
        self.cpu_peak = 0.0

        # Memória
        self.memory_samples = []
        self.memory_initial = 0.0
        self.memory_final = 0.0
        self.memory_average = 0.0
        self.memory_peak = 0.0

        # Monitoramento
        self.sample_interval = sample_interval
        self._monitoring = False
        self._monitor_thread = None

    def start(self):
        self.start_time = time.perf_counter()

        self.memory_initial = (
            self.process.memory_info().rss / (1024 ** 2)
        )

        # Inicializa a leitura da CPU
        self.process.cpu_percent(interval=None)

        self._monitoring = True

        self._monitor_thread = threading.Thread(
            target=self._monitor_resources,
            daemon=True
        )

        self._monitor_thread.start()

    def _monitor_resources(self):
        while self._monitoring:
            cpu = self.process.cpu_percent(interval=None)

            memory = (
                self.process.memory_info().rss / (1024 ** 2)
            )

            self.cpu_samples.append(cpu)
            self.memory_samples.append(memory)

            time.sleep(self.sample_interval)

    def register_llm_call(self, agent_name, usage_metadata=None):
        """
        Registra uma chamada realizada por um agente ao LLM.
        """

        self.llm_calls += 1

        if agent_name not in self.agent_calls:
            self.agent_calls[agent_name] = 0

        self.agent_calls[agent_name] += 1

        if usage_metadata:
            self.register_tokens(
                agent_name,
                usage_metadata
            )

    def register_message(self, sender, receiver):
        """
        Registra uma mensagem enviada diretamente
        de um agente para outro.
        """

        self.messages_sent += 1

        self.message_log.append(
            {
                "sender": sender,
                "receiver": receiver
            }
        )

    def register_tokens(self, agent_name, usage_metadata):
        input_tokens = usage_metadata.get(
            "input_tokens",
            0
        )

        output_tokens = usage_metadata.get(
            "output_tokens",
            0
        )

        total_tokens = usage_metadata.get(
            "total_tokens",
            0
        )

        output_details = usage_metadata.get(
            "output_token_details",
            {}
        )

        reasoning_tokens = output_details.get(
            "reasoning",
            0
        )

        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.total_tokens += total_tokens
        self.reasoning_tokens += reasoning_tokens

        if agent_name not in self.agent_tokens:
            self.agent_tokens[agent_name] = {
                "input_tokens": 0,
                "output_tokens": 0,
                "reasoning_tokens": 0,
                "total_tokens": 0
            }

        self.agent_tokens[agent_name]["input_tokens"] += (
            input_tokens
        )

        self.agent_tokens[agent_name]["output_tokens"] += (
            output_tokens
        )

        self.agent_tokens[agent_name]["reasoning_tokens"] += (
            reasoning_tokens
        )

        self.agent_tokens[agent_name]["total_tokens"] += (
            total_tokens
        )

    def finish(self):
        self.end_time = time.perf_counter()

        self._monitoring = False

        if self._monitor_thread:
            self._monitor_thread.join()

        self.memory_final = (
            self.process.memory_info().rss / (1024 ** 2)
        )

        if self.cpu_samples:
            self.cpu_average = (
                sum(self.cpu_samples)
                / len(self.cpu_samples)
            )

            self.cpu_peak = max(self.cpu_samples)

        if self.memory_samples:
            self.memory_average = (
                sum(self.memory_samples)
                / len(self.memory_samples)
            )

            self.memory_peak = max(
                self.memory_samples
            )
        else:
            self.memory_average = self.memory_final
            self.memory_peak = self.memory_final

    def get_results(self):
        execution_time = (
            self.end_time - self.start_time
        )

        return {
            "execution_time_seconds": execution_time,

            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "reasoning_tokens": self.reasoning_tokens,
            "total_tokens": self.total_tokens,

            "llm_calls": self.llm_calls,
            "messages_sent": self.messages_sent,

            "agent_calls": self.agent_calls,
            "agent_tokens": self.agent_tokens,
            "message_log": self.message_log,

            "cpu_average_percent":
                self.cpu_average,

            "cpu_peak_percent":
                self.cpu_peak,

            "memory_initial_mb":
                self.memory_initial,

            "memory_final_mb":
                self.memory_final,

            "memory_average_mb":
                self.memory_average,

            "memory_peak_mb":
                self.memory_peak
        }