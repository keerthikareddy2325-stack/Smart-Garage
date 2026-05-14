from reportlab.platypus import SimpleDocTemplate,Table
from reportlab.lib.pagesizes import letter

def generate_invoice(data):

    file="invoice.pdf"

    pdf=SimpleDocTemplate(file,pagesize=letter)

    table=Table(data)

    elements=[]
    elements.append(table)

    pdf.build(elements)

    return file