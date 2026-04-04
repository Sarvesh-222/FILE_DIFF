import pdfplumber as pp
import Backend as bk
import CompleteSentenceMaker as csm


def Extract_text_from_pdf(pdf_path) -> list:
    lines:list= []
    
    with pp.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                for line in text.split("\n"):
                    line = line.strip()
                    if line:
                        lines.append(line)
    joinedLines = csm.JoinLines(lines)
    return joinedLines


        


            
# OGlines = Extract_text_from_pdf(r"C:\Users\RBI\Downloads\original.pdf")
# NEWlines = Extract_text_from_pdf(r"C:\Users\RBI\Downloads\modified.pdf")

# print("\nOriginal Lines:")
# print(OGlines)

# print("\nModified Lines:")
# print(NEWlines) 

# bk.CheckFiles(OGlines, NEWlines)       