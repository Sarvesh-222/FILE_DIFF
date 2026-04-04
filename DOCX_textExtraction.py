from docx import Document
import CompleteSentenceMaker as csm
import Backend as bk


def Extract_text_from_docx(docx_path) -> list:
    lines:list= []

    doc = Document(docx_path)
    
    for para in doc.paragraphs:
        text = para.text.strip()
        text = " ".join(text.split())
        if text != '':
            lines.append(text)
            
    joinedLines = csm.JoinLines(lines)
    return joinedLines
    
# OGLines = Extract_text_from_docx(r"C:\Users\RBI\Desktop\Original.docx")
# NewLines = Extract_text_from_docx(r"C:\Users\RBI\Desktop\Modified.docx")

# bk.CheckFiles(OGLines,NewLines)