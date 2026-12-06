from dataclasses import dataclass, field
from .io import tokenize

@dataclass
class LineStorage:
    words: list = field(default_factory=list)
    shifts: list = field(default_factory=list)

def read_input(storage, stream):
    storage.words = list(tokenize(stream))

def circular_shift(storage):
    storage.shifts.clear()
    for words in storage.words:
        for i in range(len(words)):
            storage.shifts.append(' '.join(words[i:] + words[:i]))

def alphabetize(storage):
    storage.shifts.sort(key=str.casefold)

def output(storage, sink):
    for line in storage.shifts:
        sink.write(line + '\n')

def run(stream, sink):
    storage = LineStorage()
    read_input(storage, stream)
    circular_shift(storage)
    alphabetize(storage)
    output(storage, sink)
