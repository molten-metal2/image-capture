"""
Apple image capture tool for building a classification training dataset.

Keyboard controls:
    SPACE  — capture current frame and save to the active grade folder
    g      — toggle grade between 'good' and 'bad'
    v      — change apple variety (prompts in terminal)
    q      — quit

Images are saved to:
    <output_dir>/<grade>/<variety>_<sequence>.jpg

Example:
    dataset/good/royal_gala_001.jpg
    dataset/bad/fuji_012.jpg
"""

import cv2
from pathlib import Path

from camera import initialize_camera

DEFAULT_OUTPUT_DIR = "dataset"
WINDOW_NAME = "Apple Capture"


def run(output_dir=DEFAULT_OUTPUT_DIR):
    """
    Capture loop for building a labelled apple image dataset.

    Steps:
    1. Prompt for the apple variety.
    2. Open the Jetson camera.
    3. Show a live preview with a HUD; capture frames on keypress.
    4. Clean up camera and display on exit.
    """
    variety = _prompt_variety()
    grade = "good"
    seq = _next_sequence(output_dir)

    cap = initialize_camera()
    _print_status(variety, grade, seq)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            display = _draw_hud(frame.copy(), variety, grade, seq)
            cv2.imshow(WINDOW_NAME, display)

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break
            elif key == ord(" "):
                path = _save(frame, output_dir, grade, variety, seq)
                print(f"  saved → {path}")
                seq += 1
            elif key == ord("g"):
                grade = "bad" if grade == "good" else "good"
                _print_status(variety, grade, seq)
            elif key == ord("v"):
                variety = _prompt_variety()
                _print_status(variety, grade, seq)
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"\nDone. {seq} total images in {output_dir}/")


def _prompt_variety():
    """Ask the user to type an apple variety name. Re-prompts until non-empty."""
    while True:
        raw = input("\nApple variety (e.g. royal_gala): ").strip().lower()
        variety = raw.replace(" ", "_")
        if variety:
            return variety
        print("  Variety cannot be empty — every image needs a label.")


def _save(frame, output_dir, grade, variety, seq):
    """Write the frame to <output_dir>/<grade>/<variety>_<seq>.jpg."""
    folder = Path(output_dir) / grade
    folder.mkdir(parents=True, exist_ok=True)

    filename = f"{variety}_{seq:04d}.jpg"
    path = folder / filename
    cv2.imwrite(str(path), frame)
    return path


def _next_sequence(output_dir):
    """Scan existing images to find the next sequence number (global across all folders)."""
    root = Path(output_dir)
    if not root.exists():
        return 1

    max_seq = 0
    for img in root.rglob("*.jpg"):
        parts = img.stem.rsplit("_", 1)
        if len(parts) == 2 and parts[1].isdigit():
            max_seq = max(max_seq, int(parts[1]))
    return max_seq + 1


def _draw_hud(frame, variety, grade, seq):
    """Overlay current settings on the camera preview."""
    color = (0, 200, 0) if grade == "good" else (0, 0, 200)
    label = f"[{grade.upper()}]  {variety}  #{seq}"

    cv2.putText(frame, label, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
    cv2.putText(frame, "SPACE:capture  g:toggle grade  v:variety  q:quit",
                (20, frame.shape[0] - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    return frame


def _print_status(variety, grade, seq):
    """Print current state to terminal."""
    print(f"\n  variety: {variety}  |  grade: {grade}  |  next: #{seq}")


if __name__ == "__main__":
    run()
