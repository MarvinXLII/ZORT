from abc import ABC, abstractmethod

class Rando(ABC):
    @abstractmethod
    def run(self, *args, **kwargs):
        ...
