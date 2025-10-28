# agents/capture_agent.py

import os
import uuid
from datetime import datetime
from pdf2image import convert_from_path
from pymongo import MongoClient

# -----------------------------
# MongoDB CONNECTION
# -----------------------------
MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["papercheck"]
capture_col = db["capture_sessions"]

# -----------------------------
# CAPTURE AGENT CLASS
# -----------------------------
class CaptureAgent:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.session_id = str(uuid.uuid4())
        self.timestamp = datetime.now().isoformat()
        self.output_dir = os.path.join("uploads", "captures", self.session_id)
        os.makedirs(self.output_dir, exist_ok=True)

    def split_pdf(self):
        """Split PDF into pages (images) and store metadata in MongoDB"""
        images = convert_from_path(self.pdf_path, dpi=300)
        page_data = []

        for i, img in enumerate(images):
            page_path = os.path.join(self.output_dir, f"page_{i+1}.png")
            img.save(page_path, "PNG")

            page_entry = {
                "page_no": i + 1,
                "file_path": page_path,
                "file_name": os.path.basename(page_path)
            }
            page_data.append(page_entry)

        # Store metadata in MongoDB
        capture_doc = {
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "pdf_path": self.pdf_path,
            "num_pages": len(page_data),
            "pages": page_data
        }

        capture_col.insert_one(capture_doc)

        return {
            "session_id": self.session_id,
            "num_pages": len(page_data),
            "pages": [p["file_path"] for p in page_data]
        }



