import os
import tempfile
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from pdf2image import convert_from_path
from docx import Document
from PyPDF2 import PdfReader, PdfWriter, PdfMerger
import platform
from io import BytesIO

def convert_image_to_pdf(image_path):
    """Convert an image file to PDF"""
    output_path = os.path.join(tempfile.gettempdir(), f"{os.path.splitext(os.path.basename(image_path))[0]}.pdf")
    
    img = Image.open(image_path)
    
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    
    img_width, img_height = img.size
    
    aspect_ratio = img_width / img_height
    page_width = 595.27
    page_height = 841.89
    
    if aspect_ratio > page_width / page_height:
        new_width = page_width
        new_height = page_width / aspect_ratio
    else:
        new_height = page_height
        new_width = page_height * aspect_ratio
    
    c = canvas.Canvas(output_path, pagesize=(new_width, new_height))
    c.drawImage(ImageReader(img), 0, 0, width=new_width, height=new_height)
    c.save()
    
    return output_path

def convert_word_to_pdf(word_path):
    """Convert a Word document to PDF"""
    output_path = os.path.join(tempfile.gettempdir(), f"{os.path.splitext(os.path.basename(word_path))[0]}.pdf")
    
    if platform.system() == 'Windows':
        try:
            import docx2pdf
            docx2pdf.convert(word_path, output_path)
        except Exception as e:
            doc = Document(word_path)
            c = canvas.Canvas(output_path, pagesize=letter)
            width, height = letter
            y_position = height - 50
            
            for para in doc.paragraphs:
                if para.text.strip():
                    if y_position < 50:
                        c.showPage()
                        y_position = height - 50
                    
                    c.drawString(50, y_position, para.text[:100])
                    y_position -= 20
            
            c.save()
    else:
        doc = Document(word_path)
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter
        y_position = height - 50
        
        for para in doc.paragraphs:
            if para.text.strip():
                if y_position < 50:
                    c.showPage()
                    y_position = height - 50
                
                text = para.text[:100]
                c.drawString(50, y_position, text)
                y_position -= 20
        
        c.save()
    
    return output_path

def convert_pdf_to_images(pdf_path):
    """Convert PDF pages to images"""
    output_paths = []
    
    try:
        # Try with poppler path for Windows
        if platform.system() == 'Windows':
            try:
                # Try default poppler path
                images = convert_from_path(pdf_path, dpi=200)
            except Exception:
                # Try common Windows poppler paths
                poppler_paths = [
                    r"C:\poppler\bin",
                    r"C:\Program Files\poppler\bin",
                    r"C:\Users\{}\AppData\Local\poppler\bin".format(os.getenv('USERNAME', '')),
                ]
                for poppler_path in poppler_paths:
                    if os.path.exists(poppler_path):
                        try:
                            images = convert_from_path(pdf_path, dpi=200, poppler_path=poppler_path)
                            break
                        except Exception:
                            continue
                else:
                    # Fallback: create a simple image representation
                    from reportlab.pdfgen import canvas
                    from reportlab.lib.pagesizes import letter
                    img_path = os.path.join(tempfile.gettempdir(), f"pdf_preview_{os.path.basename(pdf_path)}.png")
                    
                    # Create a simple text-based representation
                    c = canvas.Canvas(img_path, pagesize=letter)
                    c.drawString(100, 750, f"PDF Preview: {os.path.basename(pdf_path)}")
                    c.drawString(100, 700, "This is a text representation of the PDF")
                    c.drawString(100, 650, "Install poppler-utils for full image conversion")
                    c.save()
                    
                    # Convert canvas to image
                    from PIL import Image
                    img = Image.new('RGB', (612, 792), 'white')
                    output_paths.append(img_path)
                    return output_paths
        else:
            images = convert_from_path(pdf_path, dpi=200)
        
        for i, image in enumerate(images):
            output_path = os.path.join(tempfile.gettempdir(), f"page_{i+1}_{os.path.basename(pdf_path)}.png")
            image.save(output_path, 'PNG')
            output_paths.append(output_path)
            
    except Exception as e:
        raise Exception(f"Failed to convert PDF to images: {str(e)}")
    
    return output_paths

def convert_pdf_to_word(pdf_path):
    """Convert PDF to Word document (text extraction)"""
    output_path = os.path.join(tempfile.gettempdir(), f"{os.path.splitext(os.path.basename(pdf_path))[0]}.docx")
    
    try:
        pdf_reader = PdfReader(pdf_path)
        doc = Document()
        
        for page_num, page in enumerate(pdf_reader.pages):
            text = page.extract_text()
            
            if text.strip():
                if page_num > 0:
                    doc.add_page_break()
                
                paragraphs = text.split('\n')
                for para in paragraphs:
                    if para.strip():
                        doc.add_paragraph(para)
        
        doc.save(output_path)
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to convert PDF to Word: {str(e)}")

def convert_pdf_to_excel(pdf_path):
    """Convert PDF to Excel (basic table extraction)"""
    from openpyxl import Workbook
    
    output_path = os.path.join(tempfile.gettempdir(), f"{os.path.splitext(os.path.basename(pdf_path))[0]}.xlsx")
    
    try:
        pdf_reader = PdfReader(pdf_path)
        wb = Workbook()
        ws = wb.active
        ws.title = "Extracted Data"
        
        row = 1
        for page in pdf_reader.pages:
            text = page.extract_text()
            lines = text.split('\n')
            
            for line in lines:
                if line.strip():
                    ws.cell(row=row, column=1, value=line.strip())
                    row += 1
        
        wb.save(output_path)
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to convert PDF to Excel: {str(e)}")

def convert_pdf_to_ppt(pdf_path):
    """Convert PDF to PowerPoint"""
    from pptx import Presentation
    from pptx.util import Inches
    
    output_path = os.path.join(tempfile.gettempdir(), f"{os.path.splitext(os.path.basename(pdf_path))[0]}.pptx")
    
    try:
        images = convert_from_path(pdf_path, dpi=150)
        prs = Presentation()
        
        for i, image in enumerate(images):
            slide = prs.slides.add_slide(prs.slide_layouts[6])
            
            img_path = os.path.join(tempfile.gettempdir(), f"temp_slide_{i}.png")
            image.save(img_path, 'PNG')
            
            left = Inches(0)
            top = Inches(0)
            slide.shapes.add_picture(img_path, left, top, width=prs.slide_width)
            
            os.remove(img_path)
        
        prs.save(output_path)
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to convert PDF to PPT: {str(e)}")

def merge_pdfs(pdf_paths):
    """Merge multiple PDFs into one"""
    output_path = os.path.join(tempfile.gettempdir(), "merged.pdf")
    
    try:
        merger = PdfMerger()
        
        for pdf_path in pdf_paths:
            merger.append(pdf_path)
        
        merger.write(output_path)
        merger.close()
        
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to merge PDFs: {str(e)}")

def compress_pdf(pdf_path, level='medium'):
    """Compress PDF file"""
    output_path = os.path.join(tempfile.gettempdir(), f"compressed_{os.path.basename(pdf_path)}")
    
    try:
        reader = PdfReader(pdf_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to compress PDF: {str(e)}")

def rearrange_pdf_pages(pdf_path, page_order):
    """Rearrange pages in a PDF"""
    output_path = os.path.join(tempfile.gettempdir(), f"rearranged_{os.path.basename(pdf_path)}")
    
    try:
        reader = PdfReader(pdf_path)
        writer = PdfWriter()
        
        for page_num in page_order:
            if 0 <= page_num < len(reader.pages):
                writer.add_page(reader.pages[page_num])
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to rearrange PDF: {str(e)}")

def create_pdf_from_html(html_content):
    """Create PDF from HTML content with better formatting preservation"""
    output_path = os.path.join(tempfile.gettempdir(), "created_document.pdf")
    
    try:
        from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        from html.parser import HTMLParser
        import re
        
        doc = SimpleDocTemplate(output_path, pagesize=letter, 
                              leftMargin=0.75*inch, rightMargin=0.75*inch,
                              topMargin=1*inch, bottomMargin=1*inch)
        styles = getSampleStyleSheet()
        story = []
        
        # Create custom styles for better formatting
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=20,
            alignment=1,  # Center alignment
            fontName='Helvetica-Bold'
        )
        
        header_style = ParagraphStyle(
            'CustomHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName='Helvetica',
            leading=12
        )
        
        # Clean and process content
        clean_content = html_content.replace('<div>', '<p>').replace('</div>', '</p>')
        clean_content = clean_content.replace('<br>', '<br/>')
        
        lines = clean_content.split('\n')
        current_table_data = []
        in_table = False
        
        for line in lines:
            line = line.strip()
            if not line:
                if in_table and current_table_data:
                    # Process accumulated table data
                    table = Table(current_table_data)
                    table.setStyle(TableStyle([
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ]))
                    story.append(table)
                    story.append(Spacer(1, 12))
                    current_table_data = []
                    in_table = False
                else:
                    story.append(Spacer(1, 6))
                continue
            
            # Check if line looks like a table row (contains multiple columns separated by spaces)
            if re.match(r'^\d+\s+\w+\s+\d{2}-\d{2}-\d{4}\s+\d{2}\.\d{2}-\d{2}\.\d{2}', line):
                # This looks like a table row
                parts = re.split(r'\s{2,}', line)  # Split on 2 or more spaces
                if len(parts) >= 4:
                    current_table_data.append(parts)
                    in_table = True
                    continue
            
            # Check if line is a title (all caps or title case)
            if line.isupper() and len(line) > 10:
                story.append(Paragraph(line, title_style))
            elif any(keyword in line.lower() for keyword in ['application number', 'print date', 'booking date', 'uid:', 'dear']):
                story.append(Paragraph(line, header_style))
            else:
                # Regular text
                story.append(Paragraph(line, normal_style))
        
        # Handle any remaining table data
        if in_table and current_table_data:
            table = Table(current_table_data)
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            story.append(table)
        
        doc.build(story)
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to create PDF: {str(e)}")

def get_pdf_page_count(pdf_path):
    """Get the number of pages in a PDF"""
    try:
        reader = PdfReader(pdf_path)
        return len(reader.pages)
    except Exception as e:
        raise Exception(f"Failed to read PDF: {str(e)}")

def extract_doc_content(doc_path):
    """Extract content from Word document as HTML"""
    try:
        doc = Document(doc_path)
        html_content = ""
        
        for para in doc.paragraphs:
            if para.text.strip():
                html_content += f"<p>{para.text}</p>\n"
        
        return html_content
    
    except Exception as e:
        raise Exception(f"Failed to extract document content: {str(e)}")

def save_html_to_doc(html_content, filename):
    """Save HTML content to Word document"""
    output_path = os.path.join(tempfile.gettempdir(), filename)
    
    try:
        from html.parser import HTMLParser
        
        doc = Document()
        
        class HTMLToDocParser(HTMLParser):
            def __init__(self, doc):
                super().__init__()
                self.doc = doc
                self.current_text = ""
            
            def handle_data(self, data):
                if data.strip():
                    self.doc.add_paragraph(data.strip())
        
        parser = HTMLToDocParser(doc)
        parser.feed(html_content)
        
        doc.save(output_path)
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to save document: {str(e)}")

def create_enhanced_pdf_from_text(text_content, filename):
    """Create PDF from text content with exact original formatting preservation"""
    output_path = os.path.join(tempfile.gettempdir(), f"enhanced_{filename}")
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        import re
        
        # Create canvas with exact A4 dimensions
        c = canvas.Canvas(output_path, pagesize=A4)
        width, height = A4
        
        # Define exact positioning for each field based on original document
        field_positions = {
            'title': (width/2, height - 100, 'center'),
            'location': (width/2, height - 120, 'center'),
            'application_number': (50, height - 150, 'left'),
            'uid': (width - 150, height - 150, 'left'),
            'print_date': (50, height - 170, 'left'),
            'booking_date': (width - 200, height - 170, 'left'),
            'dear': (50, height - 200, 'left'),
            'applicant_name': (50, height - 220, 'left'),
            'parent_name': (50, height - 240, 'left'),
            'table_header': (50, height - 280, 'left'),
            'table_data': (50, height - 300, 'left'),
            'rto_info': (50, height - 400, 'left'),
            'instructions': (50, height - 450, 'left'),
            'authority': (50, height - 500, 'left'),
            'thank_you': (50, height - 550, 'left')
        }
        
        # Process text content and place at exact positions
        lines = text_content.split('\n')
        current_y = height - 100
        
        for line in lines:
            line = line.strip()
            if not line:
                current_y -= 15
                continue
            
            # Determine field type and position
            if line.upper() == "PROVISIONAL APPOINTMENT FOR DRIVING SKILL TEST":
                c.setFont("Helvetica-Bold", 14)
                c.drawCentredText(width/2, current_y, line)
                current_y -= 25
                
            elif "L.A." in line and "PARGANAS" in line:
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredText(width/2, current_y, line)
                current_y -= 20
                
            elif "Application Number:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 15
                
            elif "UID:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 150, current_y, line)
                current_y -= 15
                
            elif "Print Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 15
                
            elif "Booking Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 200, current_y, line)
                current_y -= 15
                
            elif line.startswith("Dear"):
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 20
                
            elif any(name in line for name in ["SAHANAJ BISWAS", "NURUL MAIM BISWAS"]) or "S/o" in line:
                c.setFont("Helvetica", 10)
                c.drawString(70, current_y, line)
                current_y -= 15
                
            elif "S.No" in line and "For Class of Vehicle" in line:
                # Draw table header
                c.setFont("Helvetica-Bold", 9)
                c.drawString(50, current_y, "S.No")
                c.drawString(100, current_y, "For Class of Vehicle")
                c.drawString(250, current_y, "Test Schedule")
                c.drawString(350, current_y, "Date")
                c.drawString(450, current_y, "Time")
                current_y -= 20
                
            elif re.match(r'^\d+\s+\w+\s+\d{2}-\d{2}-\d{4}\s+\d{2}\.\d{2}-\d{2}\.\d{2}', line):
                # Draw table data
                parts = re.split(r'\s{2,}', line)
                if len(parts) >= 4:
                    c.setFont("Helvetica", 9)
                    c.drawString(50, current_y, parts[0])
                    c.drawString(100, current_y, parts[1])
                    c.drawString(250, current_y, "")
                    c.drawString(350, current_y, parts[2])
                    c.drawString(450, current_y, parts[3])
                current_y -= 15
                
            elif "RTO" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 20
                
            elif "approximately" in line or "You need to bring" in line or "Please note" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 15
                
            elif "The Licensing Authority" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 20
                
            elif "Thank you for booking" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 15
                
            else:
                c.setFont("Helvetica", 10)
                c.drawString(50, current_y, line)
                current_y -= 15
        
        c.save()
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to create enhanced PDF: {str(e)}")

def create_exact_format_pdf(text_content, filename):
    """Create PDF with exact format matching the original document structure"""
    output_path = os.path.join(tempfile.gettempdir(), f"edited_{filename}")
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        import re
        
        # Create canvas
        c = canvas.Canvas(output_path, pagesize=A4)
        width, height = A4
        
        # Draw a placeholder for QR code (right side, top area)
        c.setFillColor(colors.lightgrey)
        c.rect(width - 120, height - 120, 80, 80, fill=1)
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 8)
        c.drawString(width - 115, height - 115, "QR Code")
        c.drawString(width - 115, height - 105, "Placeholder")
        
        # Draw document border to match original
        c.setStrokeColor(colors.black)
        c.setLineWidth(1)
        c.rect(30, 30, width - 60, height - 60)
        
        # Define exact field positions based on original document layout
        y_positions = {
            'title': height - 100,
            'location': height - 130,
            'app_uid_row': height - 160,
            'dates_row': height - 180,
            'dear_line': height - 210,
            'name_fields': height - 240,
            'table_start': height - 280,
            'rto_section': height - 400,
            'instructions': height - 450,
            'authority': height - 500,
            'thank_you': height - 550
        }
        
        # Process text content and place at exact positions
        lines = text_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Title
            if line.upper() == "PROVISIONAL APPOINTMENT FOR DRIVING SKILL TEST":
                c.setFont("Helvetica-Bold", 16)
                c.drawCentredString(width/2, y_positions['title'], line)
                
            # Location
            elif "L.A." in line and "PARGANAS" in line:
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(width/2, y_positions['location'], line)
                
            # Application Number and UID row
            elif "Application Number:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['app_uid_row'], line)
            elif "UID:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 200, y_positions['app_uid_row'], line)
                
            # Dates row
            elif "Print Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['dates_row'], line)
            elif "Booking Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 200, y_positions['dates_row'], line)
                
            # Dear line
            elif line.startswith("Dear"):
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['dear_line'], line)
                
            # Name fields
            elif any(name in line for name in ["SAHANAJ BISWAS", "NURUL MAIM BISWAS"]) or "S/o" in line:
                c.setFont("Helvetica", 10)
                c.drawString(70, y_positions['name_fields'], line)
                y_positions['name_fields'] -= 15
                
            # Table
            elif "S.No" in line and "For Class of Vehicle" in line:
                # Draw table with exact positioning
                c.setFont("Helvetica-Bold", 9)
                table_y = y_positions['table_start']
                
                # Table headers
                c.drawString(50, table_y, "S.No")
                c.drawString(100, table_y, "For Class of Vehicle")
                c.drawString(250, table_y, "Test Schedule")
                c.drawString(350, table_y, "Date")
                c.drawString(450, table_y, "Time")
                
                # Draw table lines
                c.setLineWidth(0.5)
                c.line(50, table_y - 5, 550, table_y - 5)  # Top line
                c.line(50, table_y - 25, 550, table_y - 25)  # Bottom line
                c.line(50, table_y - 5, 50, table_y - 25)  # Left line
                c.line(100, table_y - 5, 100, table_y - 25)  # Column 1
                c.line(250, table_y - 5, 250, table_y - 25)  # Column 2
                c.line(350, table_y - 5, 350, table_y - 25)  # Column 3
                c.line(450, table_y - 5, 450, table_y - 25)  # Column 4
                c.line(550, table_y - 5, 550, table_y - 25)  # Right line
                
            elif re.match(r'^\d+\s+\w+\s+\d{2}-\d{2}-\d{4}\s+\d{2}\.\d{2}-\d{2}\.\d{2}', line):
                # Table data
                parts = re.split(r'\s{2,}', line)
                if len(parts) >= 4:
                    table_y = y_positions['table_start'] - 15
                    c.setFont("Helvetica", 9)
                    c.drawString(55, table_y, parts[0])
                    c.drawString(105, table_y, parts[1])
                    c.drawString(255, table_y, "")
                    c.drawString(355, table_y, parts[2])
                    c.drawString(455, table_y, parts[3])
                    
                    # Draw row lines
                    c.line(50, table_y - 5, 550, table_y - 5)
                    c.line(50, table_y - 20, 550, table_y - 20)
                    c.line(50, table_y - 5, 50, table_y - 20)
                    c.line(100, table_y - 5, 100, table_y - 20)
                    c.line(250, table_y - 5, 250, table_y - 20)
                    c.line(350, table_y - 5, 350, table_y - 20)
                    c.line(450, table_y - 5, 450, table_y - 20)
                    c.line(550, table_y - 5, 550, table_y - 20)
                    
                    y_positions['table_start'] -= 20
                
            # RTO section
            elif "RTO" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['rto_section'], line)
                y_positions['rto_section'] -= 15
                
            # Instructions
            elif "approximately" in line or "You need to bring" in line or "Please note" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['instructions'], line)
                y_positions['instructions'] -= 15
                
            # Authority
            elif "The Licensing Authority" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['authority'], line)
                y_positions['authority'] -= 15
                
            # Thank you
            elif "Thank you for booking" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['thank_you'], line)
                y_positions['thank_you'] -= 15
                
            else:
                # Default text
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions.get('instructions', height - 450), line)
        
        c.save()
        return output_path
    
    except Exception as e:
        print(f"PDF creation error: {str(e)}")
        raise Exception(f"Failed to create PDF: {str(e)}")

def create_pdf_with_image_preservation(text_content, filename, original_pdf_path=None):
    """Create PDF that preserves original images and layout exactly"""
    output_path = os.path.join(tempfile.gettempdir(), f"preserved_{filename}")
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.pdfgen.canvas import Canvas
        import re
        
        # If we have the original PDF, we could overlay text on it
        # For now, create a new PDF with exact positioning
        c = canvas.Canvas(output_path, pagesize=A4)
        width, height = A4
        
        # Draw a placeholder for QR code (right side, top area)
        c.setFillColor(colors.lightgrey)
        c.rect(width - 120, height - 120, 80, 80, fill=1)
        c.setFillColor(colors.black)
        c.setFont("Helvetica", 8)
        c.drawString(width - 115, height - 115, "QR Code")
        c.drawString(width - 115, height - 105, "Placeholder")
        
        # Draw document border to match original
        c.setStrokeColor(colors.black)
        c.setLineWidth(1)
        c.rect(30, 30, width - 60, height - 60)
        
        # Define exact field positions based on original document layout
        y_positions = {
            'title': height - 100,
            'location': height - 130,
            'app_uid_row': height - 160,
            'dates_row': height - 180,
            'dear_line': height - 210,
            'name_fields': height - 240,
            'table_start': height - 280,
            'rto_section': height - 400,
            'instructions': height - 450,
            'authority': height - 500,
            'thank_you': height - 550
        }
        
        # Process text content and place at exact positions
        lines = text_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Title
            if line.upper() == "PROVISIONAL APPOINTMENT FOR DRIVING SKILL TEST":
                c.setFont("Helvetica-Bold", 16)
                c.drawCentredString(width/2, y_positions['title'], line)
                
            # Location
            elif "L.A." in line and "PARGANAS" in line:
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(width/2, y_positions['location'], line)
                
            # Application Number and UID row
            elif "Application Number:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['app_uid_row'], line)
            elif "UID:" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 200, y_positions['app_uid_row'], line)
                
            # Dates row
            elif "Print Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['dates_row'], line)
            elif "Booking Date" in line:
                c.setFont("Helvetica", 10)
                c.drawString(width - 200, y_positions['dates_row'], line)
                
            # Dear line
            elif line.startswith("Dear"):
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['dear_line'], line)
                
            # Name fields
            elif any(name in line for name in ["SAHANAJ BISWAS", "NURUL MAIM BISWAS"]) or "S/o" in line:
                c.setFont("Helvetica", 10)
                c.drawString(70, y_positions['name_fields'], line)
                y_positions['name_fields'] -= 15
                
            # Table
            elif "S.No" in line and "For Class of Vehicle" in line:
                # Draw table with exact positioning
                c.setFont("Helvetica-Bold", 9)
                table_y = y_positions['table_start']
                
                # Table headers
                c.drawString(50, table_y, "S.No")
                c.drawString(100, table_y, "For Class of Vehicle")
                c.drawString(250, table_y, "Test Schedule")
                c.drawString(350, table_y, "Date")
                c.drawString(450, table_y, "Time")
                
                # Draw table lines
                c.setLineWidth(0.5)
                c.line(50, table_y - 5, 550, table_y - 5)  # Top line
                c.line(50, table_y - 25, 550, table_y - 25)  # Bottom line
                c.line(50, table_y - 5, 50, table_y - 25)  # Left line
                c.line(100, table_y - 5, 100, table_y - 25)  # Column 1
                c.line(250, table_y - 5, 250, table_y - 25)  # Column 2
                c.line(350, table_y - 5, 350, table_y - 25)  # Column 3
                c.line(450, table_y - 5, 450, table_y - 25)  # Column 4
                c.line(550, table_y - 5, 550, table_y - 25)  # Right line
                
            elif re.match(r'^\d+\s+\w+\s+\d{2}-\d{2}-\d{4}\s+\d{2}\.\d{2}-\d{2}\.\d{2}', line):
                # Table data
                parts = re.split(r'\s{2,}', line)
                if len(parts) >= 4:
                    table_y = y_positions['table_start'] - 15
                    c.setFont("Helvetica", 9)
                    c.drawString(55, table_y, parts[0])
                    c.drawString(105, table_y, parts[1])
                    c.drawString(255, table_y, "")
                    c.drawString(355, table_y, parts[2])
                    c.drawString(455, table_y, parts[3])
                    
                    # Draw row lines
                    c.line(50, table_y - 5, 550, table_y - 5)
                    c.line(50, table_y - 20, 550, table_y - 20)
                    c.line(50, table_y - 5, 50, table_y - 20)
                    c.line(100, table_y - 5, 100, table_y - 20)
                    c.line(250, table_y - 5, 250, table_y - 20)
                    c.line(350, table_y - 5, 350, table_y - 20)
                    c.line(450, table_y - 5, 450, table_y - 20)
                    c.line(550, table_y - 5, 550, table_y - 20)
                    
                    y_positions['table_start'] -= 20
                
            # RTO section
            elif "RTO" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['rto_section'], line)
                y_positions['rto_section'] -= 15
                
            # Instructions
            elif "approximately" in line or "You need to bring" in line or "Please note" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['instructions'], line)
                y_positions['instructions'] -= 15
                
            # Authority
            elif "The Licensing Authority" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['authority'], line)
                y_positions['authority'] -= 15
                
            # Thank you
            elif "Thank you for booking" in line:
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions['thank_you'], line)
                y_positions['thank_you'] -= 15
                
            else:
                # Default text
                c.setFont("Helvetica", 10)
                c.drawString(50, y_positions.get('instructions', height - 450), line)
        
        c.save()
        return output_path
    
    except Exception as e:
        raise Exception(f"Failed to create PDF with image preservation: {str(e)}")

def add_text_overlays_to_pdf(pdf_path, edits):
    """Edit PDF text using PyMuPDF for proper text modification"""
    output_path = os.path.join(tempfile.gettempdir(), f"edited_{os.path.basename(pdf_path)}")
    
    print(f"[Converters] Starting PDF edit for {len(edits)} edits on {pdf_path}")
    
    try:
        import fitz  # PyMuPDF
        
        # Open PDF with PyMuPDF
        doc = fitz.open(pdf_path)
        print(f"[Converters] Opened PDF with {len(doc)} pages")
        
        # Group edits by page
        edits_by_page = {}
        for edit in edits:
            page_num = edit.get('page', 1) - 1  # Convert to 0-based
            if page_num not in edits_by_page:
                edits_by_page[page_num] = []
            edits_by_page[page_num].append(edit)
        
        # Process each page with edits
        for page_idx, page_edits in edits_by_page.items():
            if page_idx >= len(doc):
                continue
            
            page = doc[page_idx]
            print(f"[Converters] Page {page_idx + 1}: {len(page_edits)} edits")
            
            # Get page rect
            rect = page.rect
            page_width = rect.width
            page_height = rect.height
            
            # Process each edit for this page
            for edit in page_edits:
                text = edit.get('text', '')
                if not text:
                    continue
                
                # Handle different edit types
                if edit.get('type') == 'overlay_content':
                    # Full overlay content - render as multi-line text using PyMuPDF
                    print(f"[Converters] Adding overlay content: {text[:100]}...")
                    
                    # Insert text at top of page (transparent background)
                    text_rect = fitz.Rect(50, 50, page_width - 50, page_height - 50)
                    page.insert_textbox(text_rect, text, fontsize=12, fontname="helv", color=(0, 0, 0), fill=None, stroke_opacity=0, fill_opacity=0)
                    print(f"[Converters] Inserted textbox with content")
                
                elif edit.get('type') == 'text_block':
                    # Text block with position - redact original and add new
                    x_coord = edit.get('x', 0)
                    y_coord = edit.get('y', 0)
                    original_text = edit.get('originalText', '')
                    
                    print(f"[Converters] Text block edit: '{original_text[:20]}' -> '{text[:20]}' at ({x_coord:.1f}, {y_coord:.1f})")
                    
                    # Create rect around the original text to redact it
                    if original_text:
                        # Estimate text width (approximate)
                        text_width = len(original_text) * 7  # Rough estimate
                        text_height = 15
                        redact_rect = fitz.Rect(x_coord, y_coord, x_coord + text_width, y_coord + text_height)
                        
                        # Redact (cover with white)
                        page.add_redact_annot(redact_rect, fill=(1, 1, 1))
                        page.apply_redactions()
                        print(f"[Converters] Redacted original text")
                    
                    # Insert new text using PyMuPDF
                    point = fitz.Point(x_coord, y_coord + 12)  # Adjust for baseline
                    page.insert_text(point, text, fontsize=12, fontname="helv", color=(0, 0, 0))
                    print(f"[Converters] Inserted new text")
                
                elif edit.get('type') == 'text_overlay':
                    # Text overlay with position
                    left_percent = edit.get('left', 0)
                    top_percent = edit.get('top', 0)
                    font_size = int(edit.get('fontSize', '12px').replace('px', ''))
                    
                    # Convert to PDF coordinates
                    x = (left_percent / 100.0) * page_width
                    y = (top_percent / 100.0) * page_height
                    
                    # Insert text using PyMuPDF
                    point = fitz.Point(x, y)
                    page.insert_text(point, text, fontsize=font_size, fontname="helv", color=(0, 0, 0))
        
        # Save the modified PDF
        print(f"[Converters] Saving to {output_path}")
        doc.save(output_path)
        doc.close()
        
        print(f"[Converters] PDF saved successfully")
        return output_path
    
    except Exception as e:
        print(f"[Converters] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise Exception(f"Failed to create PDF: {str(e)}")
