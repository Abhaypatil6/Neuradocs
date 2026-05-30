from collections.abc import Iterable


class SemanticChunker:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split(self, text: str) -> list[str]:
        cleaned = " ".join(text.split())
        if not cleaned:
            return []

        sentences = self._sentence_split(cleaned)
        chunks: list[str] = []
        current = ""

        for sentence in sentences:
            candidate = f"{current} {sentence}".strip()
            if len(candidate) <= self.chunk_size:
                current = candidate
                continue

            if current:
                chunks.append(current)

            overlap = current[-self.chunk_overlap :] if current else ""
            current = f"{overlap} {sentence}".strip()

            while len(current) > self.chunk_size:
                chunks.append(current[: self.chunk_size].strip())
                current = current[self.chunk_size - self.chunk_overlap :].strip()

        if current:
            chunks.append(current)
        return [chunk for chunk in chunks if chunk]

    def _sentence_split(self, text: str) -> Iterable[str]:
        for sentence in text.replace("?", ".").replace("!", ".").split("."):
            stripped = sentence.strip()
            if stripped:
                yield stripped
