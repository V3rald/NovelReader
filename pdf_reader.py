import fitz


class PDFReader:
    def __init__(self, path: str):
        self.path = path
        self.doc = fitz.open(path)
        self.title = self._extract_title()
        self.chapters = self._extract_chapters()

    def _extract_title(self) -> str:
        meta = self.doc.metadata
        return self.path.split("/")[-1].replace(".pdf", "")

    def _extract_chapters(self) -> list[dict]:
        toc = self.doc.get_toc()
        if toc:
            return [{"title": t[1], "page": t[2]} for t in toc]
        # this shouldnt happen with a proper light novel
        return [{"title": f"Page {i + 1}", "page": i + 1} for i in range(len(self.doc))]

    def get_page_text(self, page_number: int) -> str:
        page = self.doc[page_number - 1]
        return page.get_text()

    def get_page_count(self) -> int:
        return len(self.doc)
