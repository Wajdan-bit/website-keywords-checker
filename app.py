import os
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import pandas as pd
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import threading
import time
import uuid
from urllib.parse import urlparse
import urllib3
import PyPDF2
from docx import Document
import io

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "hardware-detector-secret-key")

# Configuration
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'docx', 'pdf'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Global storage for processing status
processing_status = {}

# Default hardware keywords
DEFAULT_KEYWORDS = [
    "computer hardware", "sell", "buy", "laptop", "laptops", "processor", 
    "processors", "graphics card", "gpu", "ssd", "hdd", "pc components", 
    "motherboard", "ram"
]

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def normalize_url(url):
    """Normalize URL by adding http:// if no scheme is present."""
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    return url

def is_valid_url(url):
    """Check if a URL is valid."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def fetch_website_content(url, timeout=10):
    """Fetch and extract text content from a website."""
    try:
        url = normalize_url(url)
        if not is_valid_url(url):
            return None, "Invalid URL format"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(
            url, 
            headers=headers, 
            timeout=timeout, 
            verify=False,  # Ignore SSL errors
            allow_redirects=True
        )
        response.raise_for_status()
        
        # Parse HTML and extract text
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "noscript", "meta", "link"]):
            script.decompose()
        
        # Extract text
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text, None
        
    except requests.exceptions.Timeout:
        return None, "Request timeout"
    except requests.exceptions.ConnectionError:
        return None, "Connection error"
    except requests.exceptions.RequestException as e:
        return None, f"Request error: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"

def check_hardware_keywords(text, keywords=None):
    """Check if text contains hardware-related keywords."""
    if not text:
        return False, []
    
    if keywords is None:
        keywords = DEFAULT_KEYWORDS
    
    text_lower = text.lower()
    found_keywords = []
    
    for keyword in keywords:
        if keyword.lower() in text_lower:
            found_keywords.append(keyword)
    
    return len(found_keywords) > 0, found_keywords

def generate_google_dorks(domain):
    """Generate Google Dorks patterns for enhanced detection."""
    # Extract domain name without www or protocol
    clean_domain = domain.replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]
    
    dorks_patterns = [
        f'site:{clean_domain} "computer hardware" OR "sell laptops" OR "buy computers"',
        f'site:{clean_domain} "graphics card" OR "gpu" OR "motherboard" OR "ram"',
        f'site:{clean_domain} "pc components" OR "processor" OR "ssd" OR "hdd"',
        f'inurl:{clean_domain} "shop" OR "store" OR "buy" OR "sell"',
        f'site:{clean_domain} "dell" OR "hp" OR "lenovo" OR "asus"',
        f'"{clean_domain}" "computer hardware" OR "laptop sales" OR "desktop computers"'
    ]
    return dorks_patterns

def analyze_single_url(url, custom_keywords=None, use_dorks=False):
    """Analyze a single URL for hardware content."""
    keywords = custom_keywords if custom_keywords else DEFAULT_KEYWORDS
    
    content, error = fetch_website_content(url)
    
    if content is None:
        return {
            'url': url,
            'status': 'NO - unreachable',
            'keywords_found': [],
            'dorks_patterns': generate_google_dorks(url) if use_dorks else [],
            'error': error
        }
    
    has_keywords, found_keywords = check_hardware_keywords(content, keywords)
    
    # Enhanced detection with Google Dorks patterns
    dorks_score = 0
    dorks_patterns = []
    
    if use_dorks:
        dorks_patterns = generate_google_dorks(url)
        # Bonus score if URL structure suggests hardware sales
        if any(term in url.lower() for term in ['shop', 'store', 'buy', 'sell', 'computer', 'tech', 'hardware']):
            dorks_score += 1
        # Bonus score if domain contains hardware-related terms
        if any(term in url.lower() for term in ['computer', 'tech', 'pc', 'laptop', 'hardware']):
            dorks_score += 1
    
    # Combine keyword detection with dorks analysis
    final_score = len(found_keywords) + dorks_score
    is_hardware_site = final_score > 0
    
    return {
        'url': url,
        'status': 'YES' if is_hardware_site else 'NO',
        'keywords_found': found_keywords,
        'dorks_patterns': dorks_patterns,
        'dorks_score': dorks_score,
        'error': None
    }

def extract_urls_from_text(text):
    """Extract URLs from text content."""
    import re
    
    # Multiple patterns to catch different URL formats
    patterns = [
        r'https?://[^\s<>"{}|\\^`\[\]]+',  # Full HTTP URLs
        r'www\.[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}[^\s<>"{}|\\^`\[\]]*',  # www URLs
        r'\b[a-zA-Z0-9.-]+\.(?:com|org|net|edu|gov|io|co|info|biz|au|uk|ca)\b[^\s<>"{}|\\^`\[\]]*',  # Domain patterns
    ]
    
    all_urls = set()
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            # Clean up the URL
            url = match.strip('.,!?;:)').lower()
            
            # Skip if it's too short or doesn't look like a URL
            if len(url) < 4 or not ('.' in url):
                continue
                
            # Skip social media and common false positives
            excluded_domains = [
                'linkedin.com', 'facebook.com', 'twitter.com', 'instagram.com', 'youtube.com',
                'microsoft.com', 'office.com', 'outlook.com', 'sendgrid.com', 'zendesk.com',
                'google.com', 'gmail.com', 'yahoo.com', 'hotmail.com', 'pinterest.com',
                'tiktok.com', 'snapchat.com', 'whatsapp.com', 'telegram.org', 'discord.com'
            ]
            if any(domain in url for domain in excluded_domains):
                continue
                
            # Add http:// if it doesn't have a scheme
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
                
            all_urls.add(url)
    
    return list(all_urls)

def process_pdf_file(file_path):
    """Extract URLs from PDF file."""
    try:
        urls = []
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text = page.extract_text()
                page_urls = extract_urls_from_text(text)
                urls.extend(page_urls)
        return list(set(urls))  # Remove duplicates
    except Exception as e:
        print(f"Error processing PDF: {e}")
        return []

def process_word_file(file_path):
    """Extract URLs from Word document."""
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        urls = extract_urls_from_text(text)
        return list(set(urls))  # Remove duplicates
    except Exception as e:
        print(f"Error processing Word document: {e}")
        return []

def find_url_column(df):
    """Find the column containing URLs."""
    # Check first column first
    first_col = df.columns[0]
    sample_values = df[first_col].dropna().head(10)
    url_count = 0
    
    for value in sample_values:
        if isinstance(value, str) and ('http' in value.lower() or '.com' in value.lower() or '.org' in value.lower()):
            url_count += 1
    
    if url_count >= len(sample_values) * 0.5:  # 50% look like URLs
        return first_col
    
    # Check other common URL column names
    possible_names = [
        'url', 'urls', 'website', 'site', 'domain', 'link', 'homepage'
    ]
    
    for name in possible_names:
        for col in df.columns:
            if name.lower() in col.lower():
                return col
    
    # Fallback to first column
    return df.columns[0]

@app.route('/')
def index():
    """Main page."""
    return render_template('index.html', default_keywords=', '.join(DEFAULT_KEYWORDS))

@app.route('/check-single', methods=['POST'])
def check_single():
    """Check a single URL."""
    data = request.get_json()
    url = data.get('url', '').strip()
    custom_keywords = data.get('custom_keywords', '')
    use_dorks = data.get('use_dorks', False)
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    # Parse custom keywords
    keywords = None
    if custom_keywords.strip():
        keywords = [k.strip() for k in custom_keywords.split(',') if k.strip()]
    
    result = analyze_single_url(url, keywords, use_dorks)
    return jsonify(result)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and start processing."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        # Generate unique ID for this processing job
        job_id = str(uuid.uuid4())
        
        # Save uploaded file
        filename = secure_filename(file.filename or 'uploaded_file')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(upload_path)
        
        # Generate output filename
        name_without_ext = os.path.splitext(unique_filename)[0]
        output_filename = f"results_{name_without_ext}.xlsx"
        output_path = os.path.join(app.config['RESULTS_FOLDER'], output_filename)
        
        # Get custom keywords and dorks setting
        custom_keywords = request.form.get('custom_keywords', '')
        use_dorks = request.form.get('use_dorks', 'false').lower() == 'true'
        keywords = None
        if custom_keywords.strip():
            keywords = [k.strip() for k in custom_keywords.split(',') if k.strip()]
        
        # Initialize processing status
        processing_status[job_id] = {
            'status': 'starting',
            'progress': 0,
            'total': 0,
            'message': 'Initializing...',
            'filename': filename,
            'output_file': output_filename,
            'start_time': datetime.now().isoformat(),
            'completed': False,
            'success': False,
            'summary': {}
        }
        
        # Start processing in background thread
        thread = threading.Thread(
            target=process_file_async,
            args=(job_id, upload_path, output_path, keywords, use_dorks)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'message': 'File uploaded successfully. Processing started.',
            'filename': filename
        })
    
    return jsonify({'error': 'Invalid file type. Please upload CSV, Excel, Word, or PDF files.'}), 400

def process_file_async(job_id, input_path, output_path, custom_keywords=None, use_dorks=False):
    """Process file in background thread."""
    try:
        processing_status[job_id]['status'] = 'processing'
        processing_status[job_id]['message'] = 'Reading file...'
        
        # Read file based on type
        if input_path.lower().endswith('.pdf'):
            # Process PDF file
            urls = process_pdf_file(input_path)
            if not urls:
                processing_status[job_id]['status'] = 'error'
                processing_status[job_id]['message'] = 'No URLs found in PDF file'
                return
            # Create dataframe from URLs
            df = pd.DataFrame({'URL': urls})
            url_column = 'URL'
        elif input_path.lower().endswith('.docx'):
            # Process Word document
            urls = process_word_file(input_path)
            if not urls:
                processing_status[job_id]['status'] = 'error'
                processing_status[job_id]['message'] = 'No URLs found in Word document'
                return
            # Create dataframe from URLs
            df = pd.DataFrame({'URL': urls})
            url_column = 'URL'
        elif input_path.lower().endswith('.csv'):
            # Process CSV file
            df = pd.read_csv(input_path)
            if df.empty:
                processing_status[job_id]['status'] = 'error'
                processing_status[job_id]['message'] = 'File is empty'
                return
            url_column = find_url_column(df)
            urls = df[url_column].dropna().tolist()
        else:
            # Process Excel file
            df = pd.read_excel(input_path)
            if df.empty:
                processing_status[job_id]['status'] = 'error'
                processing_status[job_id]['message'] = 'File is empty'
                return
            url_column = find_url_column(df)
            urls = df[url_column].dropna().tolist()
        
        total_urls = len(urls)
        
        if total_urls > 500:
            urls = urls[:500]
            df = df.head(500)
            total_urls = 500
            processing_status[job_id]['message'] = f'Processing first 500 URLs out of {len(df)} total'
        
        processing_status[job_id]['total'] = total_urls
        processing_status[job_id]['message'] = f'Processing {total_urls} URLs...'
        
        # Process URLs
        results = []
        yes_count = 0
        no_count = 0
        unreachable_count = 0
        
        keywords = custom_keywords if custom_keywords else DEFAULT_KEYWORDS
        
        for i, url in enumerate(urls):
            processing_status[job_id]['progress'] = i + 1
            processing_status[job_id]['message'] = f'Processing {i + 1} of {total_urls}: {url}'
            
            result = analyze_single_url(str(url), keywords, use_dorks)
            results.append(result)
            
            # Update counts
            if result['status'] == 'YES':
                yes_count += 1
            elif 'unreachable' in result['status']:
                unreachable_count += 1
            else:
                no_count += 1
            
            # Small delay to prevent overwhelming servers
            time.sleep(0.1)
        
        # Add results to dataframe
        df = df.head(len(results))
        df['Status'] = [r['status'] for r in results]
        df['Keywords_Found'] = [', '.join(r['keywords_found']) if r['keywords_found'] else '' for r in results]
        df['Google_Dorks_Used'] = ['Yes' if use_dorks else 'No' for _ in results]
        df['Dorks_Score'] = [r.get('dorks_score', 0) for r in results]
        df['Sample_Dorks'] = [r['dorks_patterns'][0] if r.get('dorks_patterns') else '' for r in results]
        df['Analysis_Date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Save to Excel
        df.to_excel(output_path, index=False, engine='openpyxl')
        
        # Update final status
        processing_status[job_id]['status'] = 'completed'
        processing_status[job_id]['completed'] = True
        processing_status[job_id]['success'] = True
        processing_status[job_id]['message'] = 'Processing completed successfully!'
        processing_status[job_id]['summary'] = {
            'yes_count': yes_count,
            'no_count': no_count,
            'unreachable_count': unreachable_count,
            'total_count': total_urls
        }
        
    except Exception as e:
        processing_status[job_id]['status'] = 'error'
        processing_status[job_id]['message'] = f'Error: {str(e)}'
        processing_status[job_id]['success'] = False

@app.route('/status/<job_id>')
def get_status(job_id):
    """Get processing status."""
    if job_id not in processing_status:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(processing_status[job_id])

@app.route('/download/<job_id>')
def download_results(job_id):
    """Download results file."""
    if job_id not in processing_status:
        return jsonify({'error': 'Job not found'}), 404
    
    status = processing_status[job_id]
    if not status.get('completed', False):
        return jsonify({'error': 'Job not completed yet'}), 400
    
    output_file = status['output_file']
    file_path = os.path.join(app.config['RESULTS_FOLDER'], output_file)
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'Results file not found'}), 404
    
    return send_file(file_path, as_attachment=True, download_name=output_file)

@app.route('/download-filtered/<job_id>')
def download_filtered_results(job_id):
    """Download filtered results (hardware only)."""
    if job_id not in processing_status:
        return jsonify({'error': 'Job not found'}), 404
    
    status = processing_status[job_id]
    if not status.get('completed', False):
        return jsonify({'error': 'Job not completed yet'}), 400
    
    output_file = status['output_file']
    file_path = os.path.join(app.config['RESULTS_FOLDER'], output_file)
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'Results file not found'}), 404
    
    # Read and filter the results
    df = pd.read_excel(file_path)
    filtered_df = df[df['Status'] == 'YES']
    
    # Create filtered filename
    filtered_filename = f"hardware_only_{status['output_file']}"
    filtered_path = os.path.join(app.config['RESULTS_FOLDER'], filtered_filename)
    
    # Save filtered results
    filtered_df.to_excel(filtered_path, index=False, engine='openpyxl')
    
    return send_file(filtered_path, as_attachment=True, download_name=filtered_filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)