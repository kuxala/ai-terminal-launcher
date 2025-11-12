#!/usr/bin/env python3
"""
Face Registration Script
Register authorized faces for Ghost Mode Terminal
"""

import cv2
import sys
import os
import argparse
from face_verifier import FaceVerifier


def register_face(name: str, camera_index: int = 0):
    """
    Register a new authorized face

    Args:
        name: Name identifier for the face
        camera_index: Camera device index
    """
    print("\n" + "="*60)
    print("👻 GHOST MODE TERMINAL - FACE REGISTRATION")
    print("="*60)
    print(f"\nRegistering face for: {name}")
    print("\nInstructions:")
    print("  1. Position your face clearly in the camera view")
    print("  2. Ensure good lighting")
    print("  3. Face the camera directly")
    print("  4. Press SPACE to capture")
    print("  5. Press Q to cancel")
    print("\n" + "="*60 + "\n")

    # Initialize face verifier
    face_verifier = FaceVerifier()

    # Open camera
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print("❌ Failed to open camera!")
        return False

    print("📷 Camera opened. Position your face and press SPACE when ready.")

    try:
        while True:
            ret, frame = cap.read()

            if not ret:
                print("❌ Failed to read frame")
                break

            # Mirror the frame
            frame = cv2.flip(frame, 1)

            # Add instructions overlay
            cv2.putText(
                frame,
                "Position your face and press SPACE",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Registering: {name}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # Display frame
            cv2.imshow('Face Registration', frame)

            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF

            if key == ord(' '):
                # Capture face
                print("📸 Capturing face...")

                success = face_verifier.register_face(frame, name)

                if success:
                    print(f"\n✅ Face registered successfully for '{name}'!")
                    print(f"📁 Saved to: data/authorized_faces/{name}.jpg")
                    print("\n👻 You can now use Ghost Mode Terminal!")
                    cap.release()
                    cv2.destroyAllWindows()
                    return True
                else:
                    print("\n❌ Registration failed. Please try again.")
                    print("Tips:")
                    print("  - Ensure your face is clearly visible")
                    print("  - Improve lighting")
                    print("  - Move closer to the camera")
                    print("\nPress SPACE to try again, or Q to quit.\n")

            elif key == ord('q'):
                print("\n⚠️  Registration cancelled")
                break

    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")

    finally:
        cap.release()
        cv2.destroyAllWindows()

    return False


def list_registered_faces():
    """List all registered faces"""
    faces_dir = "data/authorized_faces"

    if not os.path.exists(faces_dir):
        print("No authorized faces directory found.")
        return

    faces = [f for f in os.listdir(faces_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

    if not faces:
        print("No authorized faces registered.")
        return

    print("\n" + "="*60)
    print("📋 REGISTERED FACES")
    print("="*60)

    for i, face_file in enumerate(faces, 1):
        name = os.path.splitext(face_file)[0]
        print(f"{i}. {name}")

    print("="*60 + "\n")


def reset_faces():
    """Remove all registered faces"""
    faces_dir = "data/authorized_faces"

    if not os.path.exists(faces_dir):
        print("No authorized faces directory found.")
        return

    response = input("⚠️  Are you sure you want to remove ALL registered faces? (y/N): ")

    if response.lower() != 'y':
        print("Operation cancelled.")
        return

    for filename in os.listdir(faces_dir):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            filepath = os.path.join(faces_dir, filename)
            os.remove(filepath)
            print(f"🗑️  Removed: {filename}")

    print("\n✅ All registered faces removed.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Register faces for Ghost Mode Terminal")

    parser.add_argument(
        '--name',
        type=str,
        help='Name identifier for the face (default: prompt for input)'
    )

    parser.add_argument(
        '--camera',
        type=int,
        default=0,
        help='Camera device index (default: 0)'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List all registered faces'
    )

    parser.add_argument(
        '--reset',
        action='store_true',
        help='Remove all registered faces'
    )

    args = parser.parse_args()

    if args.list:
        list_registered_faces()
        return

    if args.reset:
        reset_faces()
        return

    # Get name if not provided
    name = args.name
    if not name:
        name = input("Enter name for face registration: ").strip()

    if not name:
        print("❌ Name cannot be empty!")
        sys.exit(1)

    # Register face
    success = register_face(name, args.camera)

    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
