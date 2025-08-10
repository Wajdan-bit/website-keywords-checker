import pandas as pd
import PyPDF2
import docx
import io
import chardet
from typing import Optional

class FileProcessor:
    """Handle processing of various file formats"""
    
    def __init__(self):
        self.supported_formats = {
            'csv': self.process_csv,
            'xlsx': self.process_excel,
            'xls': self.process_excel,
            'pdf': self.process_pdf,
            'docx': self.process_docx,
            'doc': self.process_doc,
            'txt': self.process_txt
        }
    
    def process_file(self, uploaded_file) -> Optional[str]:
        """Process uploaded file and return text content"""
        try:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            return self.supported_formats[file_extension](uploaded_file)
            
        except Exception as e:
            print(f"Error processing file {uploaded_file.name}: {str(e)}")
            return None
    
    def process_csv(self, file) -> str:
        """Process CSV files"""
        try:
            # Detect encoding
            raw_data = file.read()
            encoding = chardet.detect(raw_data)['encoding'] or 'utf-8'
            
            # Reset file pointer and read with detected encoding
            file.seek(0)
            content = file.read().decode(encoding)
            
            # Also return structured data for better analysis
            file.seek(0)
            df = pd.read_csv(file, encoding=encoding)
            
            # Convert to text for analysis
            text_content = content + "\n\n" + df.to_string()
            return text_content
            
        except Exception as e:
            print(f"Error processing CSV: {str(e)}")
            # Fallback to raw text
            file.seek(0)
            return file.read().decode('utf-8', errors='ignore')
    
    def process_excel(self, file) -> Optional[str]:
        """Process Excel files (xlsx, xls)"""
        try:
            df = pd.read_excel(file, engine='openpyxl' if file.name.endswith('.xlsx') else None)
            
            # Convert to text format
            text_content = ""
            for sheet_name in df.keys() if isinstance(df, dict) else [None]:
                if isinstance(df, dict):
                    sheet_df = df[sheet_name]
                    text_content += f"Sheet: {sheet_name}\n"
                else:
                    sheet_df = df
                
                text_content += sheet_df.to_string() + "\n\n"
            
            return text_content
            
        except Exception as e:
            print(f"Error processing Excel file: {str(e)}")
            return None
    
    def process_pdf(self, file) -> Optional[str]:
        """Process PDF files"""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text_content = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text_content += page.extract_text() + "\n"
            
            return text_content
            
        except Exception as e:
            print(f"Error processing PDF: {str(e)}")
            return None
    
    def process_docx(self, file) -> Optional[str]:
        """Process Word documents (.docx)"""
        try:
            doc = docx.Document(file)
            text_content = ""
            
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            # Extract table content
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text_content += cell.text + "\t"
                    text_content += "\n"
            
            return text_content
            
        except Exception as e:
            print(f"Error processing DOCX: {str(e)}")
            return None
    
    def process_doc(self, file) -> Optional[str]:
        """Process legacy Word documents (.doc)"""
        # Note: python-docx doesn't support .doc files
        # This is a placeholder - in production, you might use python-docx2txt or similar
        try:
            # Fallback to reading as text (will be messy but might work)
            content = file.read().decode('utf-8', errors='ignore')
            return content
        except Exception as e:
            print(f"Error processing DOC (legacy format not fully supported): {str(e)}")
            return None
    
    def process_txt(self, file) -> Optional[str]:
        """Process text files"""
        try:
            # Detect encoding
            raw_data = file.read()
            encoding = chardet.detect(raw_data)['encoding'] or 'utf-8'
            
            # Reset and read with proper encoding
            file.seek(0)
            content = file.read().decode(encoding, errors='ignore')
            return content
            
        except Exception as e:
            print(f"Error processing TXT: {str(e)}")
            return None
