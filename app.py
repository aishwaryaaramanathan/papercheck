from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from dotenv import load_dotenv
from agents.alignment_agent import AlignmentAgent
from agents.ocr_agent import OCRAgent
from agents.evaluation_agent import EvaluationAgent
from agents.coordinator_agent import CoordinatorAgent
from utils.image_processor import ImageProcessor
import logging

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize agents
alignment_agent = AlignmentAgent()
ocr_agent = OCRAgent()
evaluation_agent = EvaluationAgent()
coordinator = CoordinatorAgent(alignment_agent, ocr_agent, evaluation_agent)

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Answer sheet evaluation system is running'})

@app.route('/api/evaluate', methods=['POST'])
def evaluate_answer_sheet():
    try:
        if 'answer_sheet' not in request.files:
            return jsonify({'error': 'No answer sheet image provided'}), 400
        
        if 'answer_key' not in request.files:
            return jsonify({'error': 'No answer key image provided'}), 400
        
        answer_sheet = request.files['answer_sheet']
        answer_key = request.files['answer_key']
        
        if answer_sheet.filename == '' or answer_key.filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        # Save uploaded files
        answer_sheet_path = os.path.join(app.config['UPLOAD_FOLDER'], 'answer_sheet.jpg')
        answer_key_path = os.path.join(app.config['UPLOAD_FOLDER'], 'answer_key.jpg')
        
        answer_sheet.save(answer_sheet_path)
        answer_key.save(answer_key_path)
        
        # Process through coordinator agent
        result = coordinator.process_answer_sheet(answer_sheet_path, answer_key_path)
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Error processing answer sheet: {str(e)}")
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

@app.route('/api/align', methods=['POST'])
def align_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image = request.files['image']
        if image.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_align.jpg')
        image.save(image_path)
        
        aligned_image_path = alignment_agent.align_document(image_path)
        
        return jsonify({
            'status': 'success',
            'aligned_image_path': aligned_image_path,
            'message': 'Image aligned successfully'
        })
    
    except Exception as e:
        logger.error(f"Error aligning image: {str(e)}")
        return jsonify({'error': f'Alignment failed: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)