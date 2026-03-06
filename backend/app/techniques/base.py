from abc import ABC, abstractmethod


class BaseTechnique(ABC):
    @abstractmethod
    def generate_problem(self) -> dict:
        pass
