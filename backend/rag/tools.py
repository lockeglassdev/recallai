from pathlib import Path
from pypdf import PdfReader
from docx import Document
import polars as pl
from langchain_text_splitters import RecursiveCharacterTextSplitter

__splitter = RecursiveCharacterTextSplitter(separators=[""," ",".",",","\n","\n\n"],
                                           chunk_size=500,
                                           chunk_overlap=50)

def file_exists(path: str) -> Path | None:
    """Checks if a file exists at the given path.

    Args:
        path (str): The file path to check.

    Returns:
        Path | None: The Path object if file exists, None otherwise.
    """
    file = Path(path)

    if file.exists():
        return file
    
def extract_pdf_content(path: Path) -> str:
    """Extracts text content from a PDF file.

    Args:
        path (Path): Path to the PDF file.

    Returns:
        str: Extracted text content from all pages joined by newlines.
    """
    reader = PdfReader(path)
    pages = []

    for page in reader.pages:
        content = page.extract_text()
        pages.append(content)

    return "\n".join(pages)

def extract_text_content(path: Path) -> str:
    """Extracts text content from a plain text file.

    Args:
        path (Path): Path to the text file.

    Returns:
        str: The file content as a string.
    """
    content = ""
    
    with open(path, "r", encoding="utf-8") as file:
        content = file.read()

    return content

def extract_docx_content(path: Path) -> str:
    """Extracts text content from a DOCX file.

    Args:
        path (Path): Path to the DOCX file.

    Returns:
        str: Extracted text from all paragraphs joined by newlines.
    """
    document = Document(str(path.absolute()))
    pargraphs = []

    for p in document.paragraphs:
        pargraphs.append(p.text)

    return "\n".join(pargraphs)

def extract_csv_content(path: Path) -> list[str]:
    """Extracts content from a CSV file.

    Args:
        path (Path): Path to the CSV file.

    Returns:
        list[str]: List of formatted row strings with column names.
    """
    df = pl.read_csv(path)
    docs = []

    for fila in df.iter_rows(named=True):

        doc = "\n".join(
            f"{column}: {row}"
            for column, row in fila.items()
        )

        docs.append(doc)

    return docs

# def extract_ppt_pptx_content(path: Path) -> str:
#     md = MarkItDown()

#     doc = md.convert(path)

#     return doc.text_content

def split_text(text: str) -> list[str]:
    """Splits text into chunks using RecursiveCharacterTextSplitter.

    Args:
        text (str): The text to split into chunks.

    Returns:
        list[str]: List of text chunks.
    """
    chunks = __splitter.split_text(text)

    return chunks

def get_document_content(path: str) -> str | list[str] | None:
    """Extracts content from a document based on its file extension.

    Args:
        path (str): The file path to extract content from.

    Returns:
        str | list[str] | None: Extracted content as string, list of strings (for CSV),
            or None if file doesn't exist or is unsupported.
    """
    doc = file_exists(path)

    if doc:
        content = ""

        if path.endswith(".pdf"):
            content = extract_pdf_content(doc)
        elif path.endswith(".txt"):
            content = extract_text_content(doc)
        elif path.endswith(".docx"):
            content = extract_docx_content(doc)
        elif path.endswith(".csv"):
            content = extract_csv_content(doc)
        elif path.endswith(".txt") or path.endswith(".md"):
            content = extract_text_content(doc)

        return content