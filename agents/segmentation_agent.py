import cv2
import numpy as np
import os
from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["papercheck"]
capture_col = db["capture_sessions"]

class SegmentationAgent:
    def __init__(self, session_id):
        self.session_id = session_id
        self.session = capture_col.find_one({"session_id": session_id})
        if not self.session or "aligned_pages" not in self.session:
            raise ValueError(f"No aligned pages found for session: {session_id}")

        self.output_dir = os.path.join("uploads", "segments", session_id)
        os.makedirs(self.output_dir, exist_ok=True)
        self.segment_metadata = []

    def split_header_and_content(self, image, page_no):
        """
        Splits a page into two regions:
        1️⃣ Header (top ~20% of the page)
        2️⃣ Content (remaining ~80%)
        """
        h, w = image.shape[:2]
        header_height = int(h * 0.2)  # top 20%

        # Crop header and content
        header = image[0:header_height, :]
        content = image[header_height:h, :]

        header_path = os.path.join(self.output_dir, f"page{page_no}_header.png")
        content_path = os.path.join(self.output_dir, f"page{page_no}_content.png")

        cv2.imwrite(header_path, header)
        cv2.imwrite(content_path, content)

        # Save metadata
        self.segment_metadata.append({
            "session_id": self.session_id,
            "page_no": page_no,
            "type": "header",
            "coords": {"x": 0, "y": 0, "w": w, "h": header_height},
            "file_path": header_path
        })
        self.segment_metadata.append({
            "session_id": self.session_id,
            "page_no": page_no,
            "type": "content",
            "coords": {"x": 0, "y": header_height, "w": w, "h": h - header_height},
            "file_path": content_path
        })

        return header_path, content_path

    def run(self):
        all_segments = []

        for page in self.session["aligned_pages"]:
            page_no = page["page_no"]
            page_path = page["aligned_path"]

            print(f"✂️ Splitting page {page_no} into header and content ...")
            image = cv2.imread(page_path)
            if image is None:
                print(f"⚠️ Could not read {page_path}")
                continue

            header_path, content_path = self.split_header_and_content(image, page_no)
            all_segments.append({"page_no": page_no, "header": header_path, "content": content_path})

        # Store metadata in MongoDB
        capture_col.update_one(
            {"session_id": self.session_id},
            {"$set": {
                "segments": self.segment_metadata,
                "last_segmented": datetime.now().isoformat()
            }}
        )

        print(f"\n✅ Segmentation complete for session {self.session_id}")
        return {
            "session_id": self.session_id,
            "num_segments": len(self.segment_metadata),
            "segments": self.segment_metadata
        }

