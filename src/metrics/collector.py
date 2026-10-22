
import time
import threading
import psutil

try:
    import pynvml
except ImportError:
    pynvml = None


MB = 1024 ** 2


class MetricCollector:

    def __init__(self, sample_interval=0.1):
        self.sample_interval = sample_interval
        self.process = psutil.Process()

        self.start_time = None
        self.end_time = None

        self.input_tokens = 0
        self.output_tokens = 0
        self.reasoning_tokens = 0
        self.total_tokens = 0

        self.llm_calls = 0
        self.messages_sent = 0
        self.message_log = []
        self.agent_calls = {}
        self.agent_tokens = {}

        self.samples = {
            "python_cpu": [],
            "python_ram": [],
            "system_cpu": [],
            "system_ram": [],
            "ollama_cpu": [],
            "ollama_ram": [],
            "gpu": [],
            "vram": []
        }

        self.memory_initial = 0.0
        self.memory_final = 0.0

        self._monitoring = False
        self._monitor_thread = None
        self._ollama_processes = {}

        self.gpu_handle = None
        self._nvml_initialized = False

        if pynvml is not None:
            try:
                pynvml.nvmlInit()
                self._nvml_initialized = True
                self.gpu_handle = (
                    pynvml.nvmlDeviceGetHandleByIndex(0)
                )
            except Exception as erro:
                print(f"Monitoramento GPU indisponível: {erro}")

    def _atualizar_processos_ollama(self):
        encontrados = set()

        for proc in psutil.process_iter(["pid", "name"]):
            try:
                nome = (proc.info["name"] or "").lower()

                if "ollama" not in nome:
                    continue

                pid = proc.pid
                encontrados.add(pid)

                if pid not in self._ollama_processes:
                    proc.cpu_percent(interval=None)
                    self._ollama_processes[pid] = proc

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        for pid in list(self._ollama_processes):
            if pid not in encontrados:
                del self._ollama_processes[pid]

    def _coletar_ollama(self):
        self._atualizar_processos_ollama()

        cpu_total = 0.0
        ram_total = 0.0

        for proc in self._ollama_processes.values():
            try:
                cpu_total += proc.cpu_percent(interval=None)
                ram_total += proc.memory_info().rss / MB
            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess
            ):
                continue

        return cpu_total, ram_total

    def _monitor_resources(self):
        while self._monitoring:
            try:
                self.samples["python_cpu"].append(
                    self.process.cpu_percent(interval=None)
                )

                self.samples["python_ram"].append(
                    self.process.memory_info().rss / MB
                )

                self.samples["system_cpu"].append(
                    psutil.cpu_percent(interval=None)
                )

                self.samples["system_ram"].append(
                    psutil.virtual_memory().used / MB
                )

                ollama_cpu, ollama_ram = self._coletar_ollama()

                self.samples["ollama_cpu"].append(ollama_cpu)
                self.samples["ollama_ram"].append(ollama_ram)

                if self.gpu_handle is not None:
                    try:
                        gpu = pynvml.nvmlDeviceGetUtilizationRates(
                            self.gpu_handle
                        )
                        memoria = pynvml.nvmlDeviceGetMemoryInfo(
                            self.gpu_handle
                        )

                        self.samples["gpu"].append(gpu.gpu)
                        self.samples["vram"].append(
                            memoria.used / MB
                        )
                    except Exception:
                        pass

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied
            ):
                pass

            time.sleep(self.sample_interval)

    def start(self):
        if self._monitoring:
            raise RuntimeError(
                "O monitoramento já está em execução."
            )

        for valores in self.samples.values():
            valores.clear()

        self._ollama_processes.clear()

        self.memory_initial = (
            self.process.memory_info().rss / MB
        )

        self.process.cpu_percent(interval=None)
        psutil.cpu_percent(interval=None)
        self._atualizar_processos_ollama()

        self.start_time = time.perf_counter()
        self.end_time = None
        self._monitoring = True

        self._monitor_thread = threading.Thread(
            target=self._monitor_resources,
            daemon=True
        )
        self._monitor_thread.start()

    def register_llm_call(
        self,
        agent_name,
        usage_metadata=None
    ):
        self.llm_calls += 1

        self.agent_calls[agent_name] = (
            self.agent_calls.get(agent_name, 0) + 1
        )

        if usage_metadata:
            self.register_tokens(
                agent_name,
                usage_metadata
            )

    def register_message(self, sender, receiver):
        self.messages_sent += 1

        self.message_log.append({
            "sender": sender,
            "receiver": receiver
        })

    def register_tokens(self, agent_name, usage_metadata):
        entrada = usage_metadata.get("input_tokens", 0) or 0
        saida = usage_metadata.get("output_tokens", 0) or 0

        total = usage_metadata.get(
            "total_tokens", entrada + saida
        ) or 0

        detalhes = (
            usage_metadata.get("output_token_details") or {}
        )
        raciocinio = detalhes.get("reasoning", 0) or 0

        self.input_tokens += entrada
        self.output_tokens += saida
        self.total_tokens += total
        self.reasoning_tokens += raciocinio

        if agent_name not in self.agent_tokens:
            self.agent_tokens[agent_name] = {
                "input_tokens": 0,
                "output_tokens": 0,
                "reasoning_tokens": 0,
                "total_tokens": 0
            }

        tokens = self.agent_tokens[agent_name]
        tokens["input_tokens"] += entrada
        tokens["output_tokens"] += saida
        tokens["reasoning_tokens"] += raciocinio
        tokens["total_tokens"] += total

    def finish(self):
        if not self._monitoring:
            return

        self._monitoring = False

        if self._monitor_thread:
            self._monitor_thread.join()

        self.end_time = time.perf_counter()
        self.memory_final = (
            self.process.memory_info().rss / MB
        )

    def _media(self, chave):
        valores = self.samples[chave]
        return sum(valores) / len(valores) if valores else None

    def _pico(self, chave):
        valores = self.samples[chave]
        return max(valores) if valores else None

    def get_results(self):
        tempo = None

        if self.start_time is not None and self.end_time is not None:
            tempo = self.end_time - self.start_time

        return {
            "execution_time_seconds": tempo,

            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "reasoning_tokens": self.reasoning_tokens,
            "total_tokens": self.total_tokens,

            "llm_calls": self.llm_calls,
            "messages_sent": self.messages_sent,

            "agent_calls": self.agent_calls,
            "agent_tokens": self.agent_tokens,
            "message_log": self.message_log,

            # Campos antigos: processo Python
            "cpu_average_percent": self._media("python_cpu"),
            "cpu_peak_percent": self._pico("python_cpu"),

            "memory_initial_mb": self.memory_initial,
            "memory_final_mb": self.memory_final,
            "memory_average_mb": self._media("python_ram"),
            "memory_peak_mb": self._pico("python_ram"),

            # Sistema inteiro
            "system_cpu_average_percent": self._media("system_cpu"),
            "system_cpu_peak_percent": self._pico("system_cpu"),
            "system_ram_average_mb": self._media("system_ram"),
            "system_ram_peak_mb": self._pico("system_ram"),

            # Processos Ollama
            "ollama_cpu_average_percent": self._media("ollama_cpu"),
            "ollama_cpu_peak_percent": self._pico("ollama_cpu"),
            "ollama_memory_average_mb": self._media("ollama_ram"),
            "ollama_memory_peak_mb": self._pico("ollama_ram"),

            # GPU NVIDIA
            "gpu_average_percent": self._media("gpu"),
            "gpu_peak_percent": self._pico("gpu"),
            "vram_average_mb": self._media("vram"),
            "vram_peak_mb": self._pico("vram")
        }

    def close(self):
        if self._monitoring:
            self.finish()

        if self._nvml_initialized:
            pynvml.nvmlShutdown()
            self._nvml_initialized = False
