from hashlib import sha256
from pathlib import Path


class RawDocumentStore:
    def __init__(self, base_path: str) -> None:
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def save(self, url: str, html: str, text: str) -> str:
        file_name = f"{sha256(url.encode('utf-8')).hexdigest()}.txt"
        destination = self.base_path / file_name
        destination.write_text(text, encoding="utf-8")
        html_destination = self.base_path / file_name.replace(".txt", ".html")
        html_destination.write_text(html, encoding="utf-8")
        return str(destination)
