from flask import Flask, request, send_file, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import tempfile
from pathlib import Path
import uuid
import json
import platform
from PyPDF2 import PdfReader
from converters import (
    convert_image_to_pdf,
    convert_word_to_pdf,
    convert_pdf_to_images,
    convert_pdf_to_word,
    convert_pdf_to_excel,
    convert_pdf_to_ppt,
    merge_pdfs,
    compress_pdf,
    rearrange_pdf_pages,
    create_pdf_from_html,
    get_pdf_page_count,
    extract_doc_content,
    save_html_to_doc,
    create_enhanced_pdf_from_text,
    create_exact_format_pdf,
    add_text_overlays_to_pdf
)

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = tempfile.mkdtemp()

ALLOWED_EXTENSIONS = {
    'image': {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'},
    'word': {'docx', 'doc'},
    'pdf': {'pdf'},
    'excel': {'xls', 'xlsx'},
    'ppt': {'ppt', 'pptx'}
}

def allowed_file(filename, file_type):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS.get(file_type, set())

def get_file_extension(filename):
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

def clean_pdf_text(text):
    """Clean and format PDF text while preserving exact structure"""
    if not text:
        return ""
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Preserve original line structure
        original_line = line
        
        # Remove only trailing whitespace, keep leading spaces for indentation
        line = line.rstrip()
        
        # Always preserve empty lines for proper spacing
        if not line:
            cleaned_lines.append('')
            continue
        
        # Preserve all meaningful content with exact formatting
        cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

@app.route('/api/convert', methods=['POST'])
def convert_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        conversion_type = request.form.get('conversion_type')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not conversion_type:
            return jsonify({'error': 'No conversion type specified'}), 400
        
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{filename}")
        file.save(input_path)
        
        output_path = None
        output_filename = None
        
        if conversion_type == 'image_to_pdf':
            if not allowed_file(filename, 'image'):
                return jsonify({'error': 'Invalid image file'}), 400
            output_path = convert_image_to_pdf(input_path)
            output_filename = f"{Path(filename).stem}.pdf"
        
        elif conversion_type == 'word_to_pdf':
            if not allowed_file(filename, 'word'):
                return jsonify({'error': 'Invalid Word file'}), 400
            output_path = convert_word_to_pdf(input_path)
            output_filename = f"{Path(filename).stem}.pdf"
        
        elif conversion_type == 'pdf_to_images' or conversion_type == 'pdf_to_image':
            if not allowed_file(filename, 'pdf'):
                return jsonify({'error': 'Invalid PDF file'}), 400
            output_paths = convert_pdf_to_images(input_path)
            if len(output_paths) == 1:
                output_path = output_paths[0]
                output_filename = f"{Path(filename).stem}.png"
            else:
                import zipfile
                zip_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_images.zip")
                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    for idx, img_path in enumerate(output_paths):
                        zipf.write(img_path, f"page_{idx+1}.png")
                output_path = zip_path
                output_filename = f"{Path(filename).stem}_images.zip"
        
        elif conversion_type == 'pdf_to_word':
            if not allowed_file(filename, 'pdf'):
                return jsonify({'error': 'Invalid PDF file'}), 400
            output_path = convert_pdf_to_word(input_path)
            output_filename = f"{Path(filename).stem}.docx"
        
        elif conversion_type == 'pdf_to_excel':
            if not allowed_file(filename, 'pdf'):
                return jsonify({'error': 'Invalid PDF file'}), 400
            output_path = convert_pdf_to_excel(input_path)
            output_filename = f"{Path(filename).stem}.xlsx"
        
        elif conversion_type == 'pdf_to_ppt':
            if not allowed_file(filename, 'pdf'):
                return jsonify({'error': 'Invalid PDF file'}), 400
            output_path = convert_pdf_to_ppt(input_path)
            output_filename = f"{Path(filename).stem}.pptx"
        
        elif conversion_type == 'excel_to_pdf':
            if not allowed_file(filename, 'excel'):
                return jsonify({'error': 'Invalid Excel file'}), 400
            return jsonify({'error': 'Excel to PDF conversion requires additional setup'}), 501
        
        elif conversion_type == 'ppt_to_pdf':
            if not allowed_file(filename, 'ppt'):
                return jsonify({'error': 'Invalid PowerPoint file'}), 400
            return jsonify({'error': 'PPT to PDF conversion requires additional setup'}), 501
        
        else:
            return jsonify({'error': 'Invalid conversion type'}), 400
        
        if output_path and os.path.exists(output_path):
            response = send_file(
                output_path,
                as_attachment=True,
                download_name=output_filename
            )
            
            @response.call_on_close
            def cleanup():
                try:
                    os.remove(input_path)
                    if os.path.exists(output_path):
                        os.remove(output_path)
                except:
                    pass
            
            return response
        else:
            return jsonify({'error': 'Conversion failed'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/merge', methods=['POST'])
def merge():
    try:
        files = request.files.getlist('files')
        
        if len(files) < 2:
            return jsonify({'error': 'At least 2 PDF files required'}), 400
        
        temp_paths = []
        for file in files:
            if not allowed_file(file.filename, 'pdf'):
                return jsonify({'error': 'All files must be PDF'}), 400
            
            unique_id = str(uuid.uuid4())
            temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
            file.save(temp_path)
            temp_paths.append(temp_path)
        
        output_path = merge_pdfs(temp_paths)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name='merged.pdf'
        )
        
        @response.call_on_close
        def cleanup():
            try:
                for path in temp_paths:
                    os.remove(path)
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compress', methods=['POST'])
def compress():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        level = request.form.get('level', 'medium')
        
        if not allowed_file(file.filename, 'pdf'):
            return jsonify({'error': 'Invalid PDF file'}), 400
        
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
        file.save(input_path)
        
        output_path = compress_pdf(input_path, level)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"compressed_{file.filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                os.remove(input_path)
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/rearrange', methods=['POST'])
def rearrange():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        order = json.loads(request.form.get('order', '[]'))
        
        if not allowed_file(file.filename, 'pdf'):
            return jsonify({'error': 'Invalid PDF file'}), 400
        
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
        file.save(input_path)
        
        output_path = rearrange_pdf_pages(input_path, order)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"rearranged_{file.filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                os.remove(input_path)
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/pdf-pages', methods=['POST'])
def get_pages():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
        file.save(input_path)
        
        page_count = get_pdf_page_count(input_path)
        
        os.remove(input_path)
        
        return jsonify({'pages': list(range(page_count))})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/create-pdf', methods=['POST'])
def create_pdf():
    try:
        content = request.form.get('content', '')
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        output_path = create_pdf_from_html(content)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name='document.pdf'
        )
        
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/doc-content', methods=['POST'])
def get_doc_content():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
        file.save(input_path)
        
        content = extract_doc_content(input_path)
        
        os.remove(input_path)
        
        return jsonify({'content': content})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-doc', methods=['POST'])
def save_doc():
    try:
        content = request.form.get('content', '')
        filename = request.form.get('filename', 'document.docx')
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        output_path = save_html_to_doc(content, filename)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"edited_{filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sign', methods=['POST'])
def sign_document():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        signature_data = request.form.get('signature', '')
        
        return jsonify({'message': 'Signature feature requires PDF.js integration', 'status': 'pending'}), 501
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-edited-pdf', methods=['POST'])
def save_edited_pdf():
    try:
        content = request.form.get('content', '')
        filename = request.form.get('filename', 'edited_document.pdf')
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        # Create PDF with exact positioning and visual elements preservation
        output_path = create_exact_format_pdf(content, filename)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"edited_{filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload-pdf', methods=['POST'])
def upload_pdf():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, 'pdf'):
            return jsonify({'error': 'Invalid PDF file'}), 400
        
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{filename}")
        file.save(input_path)
        
        # Store the original PDF for later editing (copy the file)
        import shutil
        stored_pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], f"stored_{unique_id}_{filename}")
        shutil.copy2(input_path, stored_pdf_path)
        
        # Extract text with positions using PyMuPDF for editing
        try:
            import base64
            import io
            import fitz  # PyMuPDF
            
            pdf_reader = PdfReader(input_path)
            page_count = len(pdf_reader.pages)
            
            # Extract text with positions using PyMuPDF
            doc = fitz.open(input_path)
            text_blocks = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                blocks = page.get_text("dict")["blocks"]
                
                for block in blocks:
                    if "lines" in block:  # Text block
                        for line in block["lines"]:
                            for span in line["spans"]:
                                text_blocks.append({
                                    'page': page_num + 1,
                                    'text': span["text"],
                                    'x': span["bbox"][0],
                                    'y': span["bbox"][1],
                                    'width': span["bbox"][2] - span["bbox"][0],
                                    'height': span["bbox"][3] - span["bbox"][1],
                                    'font': span["font"],
                                    'size': span["size"],
                                    'color': span["color"]
                                })
            
            doc.close()
            
            # Try to convert PDF pages to images with high quality
            page_images = []
            try:
                from pdf2image import convert_from_path
                
                # Try with different poppler paths for Windows
                images = None
                if platform.system() == 'Windows':
                    poppler_paths = [
                        r"C:\poppler\bin",
                        r"C:\poppler-24.08.0\Library\bin",
                        r"C:\Program Files\poppler\bin",
                        r"C:\Program Files (x86)\poppler\bin",
                    ]
                    
                    for poppler_path in poppler_paths:
                        try:
                            if os.path.exists(poppler_path):
                                images = convert_from_path(input_path, dpi=150, poppler_path=poppler_path)
                                break
                        except:
                            continue
                    
                    # If no poppler path worked, try without specifying path
                    if images is None:
                        try:
                            images = convert_from_path(input_path, dpi=150)
                        except:
                            images = None
                else:
                    images = convert_from_path(input_path, dpi=150)
                
                if images:
                    # Convert images to base64 for sending to frontend
                    for idx, image in enumerate(images):
                        buffer = io.BytesIO()
                        # Reduce image quality for faster transfer
                        image.save(buffer, format='JPEG', quality=85, optimize=True)
                        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
                        page_images.append({
                            'page_num': idx + 1,
                            'image_data': f'data:image/jpeg;base64,{img_base64}'
                        })
                
            except Exception as img_error:
                page_images = []
            
            # Clean up temp file
            os.remove(input_path)
            
            # If image conversion succeeded
            if page_images:
                return jsonify({
                    'success': True,
                    'filename': filename,
                    'page_count': page_count,
                    'page_images': page_images,
                    'text_blocks': text_blocks,  # Include extracted text with positions
                    'pdf_id': unique_id,
                    'mode': 'image',
                    'message': f'PDF "{filename}" uploaded - {page_count} page(s) - Text editing enabled'
                })
            else:
                # Fallback to text extraction mode
                full_text = ""
                for page_num in range(page_count):
                    page_text = pdf_reader.pages[page_num].extract_text()
                    if page_text:
                        cleaned_text = clean_pdf_text(page_text)
                        full_text += cleaned_text + "\n\n"
                
                return jsonify({
                    'success': True,
                    'filename': filename,
                    'page_count': page_count,
                    'full_text': full_text.strip(),
                    'pdf_id': unique_id,
                    'mode': 'text',
                    'message': f'PDF "{filename}" uploaded - {page_count} page(s) - Text mode (install Poppler for exact format)'
                })
            
        except Exception as e:
            if os.path.exists(input_path):
                os.remove(input_path)
            if os.path.exists(stored_pdf_path):
                os.remove(stored_pdf_path)
            return jsonify({'error': f'Failed to read PDF: {str(e)}'}), 500
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-exact-pdf', methods=['POST'])
def save_exact_pdf():
    """Save PDF with exact visual preservation including images"""
    try:
        content = request.form.get('content', '')
        filename = request.form.get('filename', 'exact_document.pdf')
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        # Create PDF with exact positioning and visual elements preservation
        try:
            output_path = create_exact_format_pdf(content, filename)
        except Exception as create_error:
            return jsonify({'error': f'Failed to create PDF: {str(create_error)}'}), 500
        
        if not os.path.exists(output_path):
            return jsonify({'error': 'PDF file was not created'}), 500
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"edited_{filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-edited-pdf-overlay', methods=['POST'])
def save_edited_pdf_overlay():
    """Save PDF with text overlays on original format"""
    try:
        pdf_id = request.form.get('pdf_id')
        filename = request.form.get('filename', 'edited.pdf')
        edits_json = request.form.get('edits', '[]')
        
        if not pdf_id:
            return jsonify({'error': 'No PDF ID provided'}), 400
        
        # Parse edits
        edits = json.loads(edits_json)
        
        # Find the stored PDF file
        stored_pdf_path = None
        for file in os.listdir(app.config['UPLOAD_FOLDER']):
            if file.startswith(f"stored_{pdf_id}"):
                stored_pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], file)
                break
        
        if not stored_pdf_path or not os.path.exists(stored_pdf_path):
            return jsonify({'error': 'Original PDF not found. Please re-upload the PDF.'}), 404
        
        # Add text overlays to the PDF
        from converters import add_text_overlays_to_pdf
        output_path = add_text_overlays_to_pdf(stored_pdf_path, edits)
        
        response = send_file(
            output_path,
            as_attachment=True,
            download_name=f"edited_{filename}"
        )
        
        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
                # Keep stored PDF for potential re-edits
            except:
                pass
        
        return response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Production-ready configuration
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'production') != 'production'
    
    app.run(debug=debug, host='0.0.0.0', port=port)
