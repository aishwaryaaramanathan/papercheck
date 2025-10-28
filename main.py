from agents.capture_agent import CaptureAgent
from agents.alignment_agent import AlignmentAgent
from agents.segmentation_agent import SegmentationAgent

def main():
    # --------------------------
    # Step 1: Capture PDF
    # --------------------------
    pdf_path = "uploads/student_script.pdf"   # change this to your actual input file
    capture_agent = CaptureAgent(pdf_path)
    capture_result = capture_agent.split_pdf()

    session_id = capture_result["session_id"]
    print(f"\n📄 Capture completed. Session ID: {session_id}")
    print(f"🖼️  {capture_result['num_pages']} pages saved under: uploads/captures/{session_id}/")

    # --------------------------
    # Step 2: Alignment Agent
    # --------------------------
    print("\n🧭 Running Alignment Agent...")
    align_agent = AlignmentAgent(session_id)
    align_result = align_agent.run()

    print(f"\n✅ Alignment complete for {session_id}")
    print(f"   Aligned pages saved in: uploads/aligned/{session_id}/")

    # --------------------------
    # Step 3: Segmentation Agent
    # --------------------------
    print("\n✂️  Running Segmentation Agent...")
    segment_agent = SegmentationAgent(session_id)
    segment_result = segment_agent.run()

    print(f"\n✅ Segmentation complete for {session_id}")
    print(f"   Found {segment_result['num_segments']} segments.")
    print(f"   Segments saved in: uploads/segments/{session_id}/")

  


if __name__ == "__main__":
    main()
