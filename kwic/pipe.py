from dataclasses import dataclass
from typing import Iterable, Protocol, TypeVar, Generic
from .io import tokenize

T = TypeVar('T')
@dataclass(frozen=True)
class Pipe(Generic[T]):
    items: Iterable[T]

class Filter(Protocol):
    def apply(self, incoming: Pipe) -> Pipe: ...

class InputFilter:
    def apply(self, incoming):
        return Pipe(tokenize(incoming.items))

class ShiftFilter:
    def apply(self, incoming):
        def shifts():
            for words in incoming.items:
                for i in range(len(words)):
                    yield ' '.join(words[i:] + words[:i])
        return Pipe(shifts())

class UniqueFilter:
    def apply(self, incoming):
        def unique():
            seen = set()
            for line in incoming.items:
                key = line.casefold()
                if key not in seen:
                    seen.add(key)
                    yield line
        return Pipe(unique())

class SortFilter:
    def apply(self, incoming):
        return Pipe(sorted(incoming.items, key=str.casefold))

class OutputFilter:
    def __init__(self, sink):
        self.sink = sink
    def apply(self, incoming):
        for line in incoming.items:
            self.sink.write(line + '\n')
        return Pipe(())

def run(stream, sink, unique=False):
    channel = Pipe(stream)
    stages = [InputFilter(), ShiftFilter()]
    if unique:
        stages.append(UniqueFilter())
    stages += [SortFilter(), OutputFilter(sink)]
    for stage in stages:
        channel = stage.apply(channel)
