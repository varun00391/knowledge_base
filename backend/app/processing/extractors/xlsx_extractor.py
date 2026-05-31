import io

from openpyxl import load_workbook

from app.processing.extractors.base import ExtractorResult, count_words


class XLSXExtractor:
    def extract(self, file_bytes: bytes, filename: str) -> ExtractorResult:
        workbook = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
        segments: list[dict[str, str]] = []
        total_words = 0

        for sheet in workbook.sheetnames:
            worksheet = workbook[sheet]
            rows: list[str] = []
            for row in worksheet.iter_rows(values_only=True):
                cells = [str(cell).strip() for cell in row if cell is not None and str(cell).strip()]
                if cells:
                    rows.append(" | ".join(cells))
            if rows:
                combined = "\n".join(rows)
                segments.append({"text": combined, "location": f"sheet_{sheet}"})
                total_words += count_words(combined)

        workbook.close()
        metadata = {
            "sheet_count": len(workbook.sheetnames),
            "word_count": total_words,
            "file_type": "xlsx",
        }
        return ExtractorResult(raw_segments=segments, metadata=metadata)
