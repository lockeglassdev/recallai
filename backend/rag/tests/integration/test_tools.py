import rag.tools as tl

csv_path = "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/ecommerce_orders_dataset.csv"
pdf_path = "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/NIPS-2017-attention-is-all-you-need-Paper.pdf"
textfile_path = "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/some.txt"
word_path = "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/ai.docx"
pwpnt_path = "C:/Users/block/OneDrive/Documentos/lockeglassdev/Projects/recallai/backend/rag/tests/integration/test_docs/351Depreciation.ppt"

class TestTools:
    def test_extract_csv_content(self) -> None:
        doc = tl.file_exists(csv_path)

        assert doc is not None

        if doc:
            content = tl.extract_csv_content(doc)
            print(content[0])

            assert isinstance(content, list)

    def test_file_exists(self) -> None:
        doc = tl.file_exists(csv_path)

        assert doc is not None

    def test_extract_pdf_content(self) -> None:
        doc = tl.file_exists(pdf_path)

        if doc:
            content = tl.extract_pdf_content(doc)

            print(content)

            assert content is not None
            assert isinstance(content,str)
    
    def test_extract_textfile_content(self) -> None:
        doc = tl.file_exists(textfile_path)

        if doc:
            content = tl.extract_text_content(doc)

            print(content)

            assert content is not None
            assert isinstance(content,str)
    
    def test_extract_docx_content(self) -> None:
        doc = tl.file_exists(word_path)

        if doc:
            content = tl.extract_docx_content(doc)

            print(content)

            assert content is not None
            assert isinstance(content,str)

    # def test_extract_ppt_pptx_content(self) -> None:
    #     doc = tl.file_exists(pwpnt_path)

    #     if not doc:
    #         print(f"Warning: PowerPoint file not found at {pwpnt_path}")
    #         return

    #     content = tl.extract_ppt_pptx_content(doc)

    #     print(content)

    #     assert content is not None
    #     assert isinstance(content,str)