import cv2
import numpy as np
import os
from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["papercheck"]
capture_col = db["capture_sessions"]

class AlignmentAgent:
    def __init__(self, session_id):
        self.session_id = session_id
        self.session = capture_col.find_one({"session_id": session_id})
        if not self.session:
            raise ValueError(f"No session found for ID: {session_id}")

        self.output_dir = os.path.join("uploads", "aligned", session_id)
        os.makedirs(self.output_dir, exist_ok=True)
        self.metrics = []

    # ------------------ UTILITIES ------------------
    def enhance_image(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        return clahe.apply(gray)

    def remove_noise(self, image):
        return cv2.fastNlMeansDenoising(image, None, 30, 7, 21)

    # ------------------ MAIN ALIGNMENT ------------------
    def find_page_contour(self, image):
        """Return the contour representing the full sheet."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5,5), 0)
        edged = cv2.Canny(blur, 75, 200)

        cnts, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        h, w = image.shape[:2]
        image_area = h * w
        best_contour = None

        for c in cnts:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                area = cv2.contourArea(approx)
                if area > 0.3 * image_area:  # at least 30% of total image area
                    x, y, w_c, h_c = cv2.boundingRect(approx)
                    aspect_ratio = w_c / float(h_c)
                    if 0.6 <= aspect_ratio <= 0.8 or 0.8 <= aspect_ratio <= 1.3:
                        best_contour = approx
                        break

        if best_contour is None:
            # fallback: use the full image rectangle
            h, w = image.shape[:2]
            best_contour = np.array([[[0,0]], [[w-1,0]], [[w-1,h-1]], [[0,h-1]]])

        return best_contour

    def four_point_transform(self, image, contour):
        pts = contour.reshape(4, 2).astype("float32")
        s = pts.sum(axis=1)
        rect = np.zeros((4, 2), dtype="float32")
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]

        (tl, tr, br, bl) = rect
        widthA = np.linalg.norm(br - bl)
        widthB = np.linalg.norm(tr - tl)
        heightA = np.linalg.norm(tr - br)
        heightB = np.linalg.norm(tl - bl)
        maxWidth = int(max(widthA, widthB))
        maxHeight = int(max(heightA, heightB))

        dst = np.array([
            [0, 0],
            [maxWidth - 1, 0],
            [maxWidth - 1, maxHeight - 1],
            [0, maxHeight - 1]], dtype="float32")

        M = cv2.getPerspectiveTransform(rect, dst)
        warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
        return warped, M

    def process_page(self, page_path):
        image = cv2.imread(page_path)
        if image is None:
            print(f"⚠️ Could not read {page_path}")
            return None

        denoised = self.remove_noise(image)
        enhanced = self.enhance_image(denoised)
        enhanced_bgr = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)

        contour = self.find_page_contour(enhanced_bgr)
        warped, matrix = self.four_point_transform(enhanced_bgr, contour)

        h, w = warped.shape[:2]
        aspect_ratio = round(w / h, 3)

        self.metrics.append({
            "page": os.path.basename(page_path),
            "width": w,
            "height": h,
            "aspect_ratio": aspect_ratio,
            "transform_matrix": matrix.tolist()
        })

        return warped

    def run(self):
        processed_pages = []

        for page in self.session["pages"]:
            page_no = page["page_no"]
            path = page["file_path"]
            print(f"🧭 Aligning page {page_no} ...")

            aligned = self.process_page(path)
            if aligned is not None:
                out_path = os.path.join(self.output_dir, f"aligned_{page_no}.png")
                cv2.imwrite(out_path, aligned)
                processed_pages.append({"page_no": page_no, "aligned_path": out_path})

        capture_col.update_one(
            {"session_id": self.session_id},
            {"$set": {
                "aligned_pages": processed_pages,
                "alignment_metrics": self.metrics,
                "last_aligned": datetime.now().isoformat()
            }}
        )

        print(f"✅ Alignment complete for session {self.session_id}")
        return {"session_id": self.session_id, "aligned_pages": processed_pages, "metrics": self.metrics}



