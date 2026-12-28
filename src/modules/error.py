import time # type: ignore

class MachineError(Exception):
    def __init__(self, module: str, reason: str, value=None):
        self.module = module
        self.reason = reason
        self.value = value
        self.timestamp = time.ticks_ms()
        super().__init__(f"[{self.timestamp}ms] [{self.module}] {self.reason} (value={self.value})")

    def save(self, filepath: str = "error.log"):
        with open(filepath, "a") as f:
            f.write(str(self) + "\n")
            