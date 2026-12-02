"""
JARVIS GOAT — Face Training Script
Run this once to train JARVIS with multiple angles of your face.
It captures 10 photos with guidance, then trains the face recognition.

Usage: python train_face.py
"""
import cv2
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools.face_memory import FaceMemory

POSES = [
    "📸 1/10: Look STRAIGHT at the camera",
    "👈 2/10: Turn head slightly LEFT",
    "👉 3/10: Turn head slightly RIGHT",
    "👆 4/10: Tilt head slightly UP",
    "👇 5/10: Tilt head slightly DOWN",
    "📸 6/10: Move CLOSER to camera",
    "📸 7/10: Move FURTHER from camera",
    "👈 8/10: Look LEFT (more than before)",
    "👉 9/10: Look RIGHT (more than before)",
    "📸 10/10: Look STRAIGHT again (final)",
]

def main():
    name = input("Enter your name (e.g., Aditya Dugar): ").strip()
    if not name:
        print("Name required!")
        return

    relationship = input("Relationship (e.g., owner, friend) [owner]: ").strip() or "owner"

    print(f"\n🎭 Training face recognition for: {name}")
    print("Camera will open. Follow the pose instructions.")
    print("Each pose waits 3 seconds, then captures.\n")

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Camera not available!")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    fm = FaceMemory()
    saved_images = []
    save_dir = os.path.join("data", "faces", "training")
    os.makedirs(save_dir, exist_ok=True)

    for i, pose in enumerate(POSES):
        print(f"\n{pose}")
        print("   Get ready... (3 seconds)")

        # Show live preview for 3 seconds
        start = time.time()
        while time.time() - start < 3:
            ret, frame = cap.read()
            if ret:
                # Add text overlay
                display = frame.copy()
                cv2.putText(display, pose[5:], (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.putText(display, f"Capturing in {3 - int(time.time()-start)}...",
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.imshow("JARVIS Face Training", display)
                cv2.waitKey(30)

        # Capture frame
        ret, frame = cap.read()
        if ret:
            img_path = os.path.join(save_dir, f"{name.replace(' ', '_')}_pose_{i+1}.jpg")
            cv2.imwrite(img_path, frame)
            saved_images.append(img_path)
            print(f"   ✅ Captured! ({img_path})")

            # Show captured frame briefly
            cv2.putText(frame, "CAPTURED!", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)
            cv2.imshow("JARVIS Face Training", frame)
            cv2.waitKey(500)
        else:
            print(f"   ❌ Failed to capture!")

    cap.release()
    cv2.destroyAllWindows()

    # Train from all captured images
    print(f"\n🔧 Training from {len(saved_images)} images...")
    result = fm.train_from_images(name, saved_images, relationship=relationship)
    print(f"✅ {result}")

    print(f"\n🎉 Face training complete for {name}!")
    print(f"   JARVIS will now recognize you from multiple angles.")
    print(f"   Restart JARVIS to apply the new face data.")

if __name__ == "__main__":
    main()
