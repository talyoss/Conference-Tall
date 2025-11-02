"""
Author: Tal Yossepowitch
Project: Zoom Project
File: Client-Side video
"""


import cv2
import pickle

import protocol
from constants import *


class Video(object):

    @staticmethod
    def send_video(conn):
        """Send video frames from the camera."""
        video_capture = cv2.VideoCapture(DEFAULT_CAM_INDEX)
        if not video_capture.isOpened():
            print("[!] Error: Could not open webcam.")
            return

        # Set resolution for improved performance
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        try:
            while True:
                ret, frame = video_capture.read()
                if not ret:
                    print("[!] Failed to capture frame")
                    break

                # Encode with a lower JPEG quality for faster transmission
                ret, encoded_frame = cv2.imencode(
                    '.jpg', frame, [
                        int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY])
                serialized_frame = pickle.dumps(encoded_frame)
                protocol.Protocol.send_bin(conn, serialized_frame)
        except Exception:
            print("[!] Video connection closed. Exiting...")
            exit()  # Graceful shutdown
        finally:
            # Release resources after video transmission ends
            cv2.destroyAllWindows()
            video_capture.release()
            conn[SOCK].close()

    def recv_grid(self, conn):
        """Receive and display the video grid using OpenCV."""
        while True:
            try:
                grid_data = protocol.Protocol.recv_bin(conn)
                grid_frame = pickle.loads(grid_data)
                frame = cv2.imdecode(grid_frame, cv2.IMREAD_COLOR)
                if frame is not None:
                    cv2.imshow("Meeting Video Grid", frame)
                    cv2.waitKey(1)
            except Exception:
                print("[!] Connection closed.")
                break
        conn[SOCK].close()
        cv2.destroyAllWindows()


def main():
    """Main function."""
    pass


if __name__ == '__main__':
    main()
