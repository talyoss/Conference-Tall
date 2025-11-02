"""
Author: Tal Yossepowitch
Project: Zoom Project
File: Server side video
"""
import cv2
import pickle
import time
import numpy as np
import protocol
from constants import *
import threading


class VideoHandle:
    def __init__(self, server):
        """Initialize the Video class with access to the server's data."""
        self.server = server
        self.last_valid_grid = None
        # Start the video grid thread
        self.video_thread = (threading.Thread
                             (target=self.generate_and_send_grid))
        self.video_thread.daemon = True
        self.video_thread.start()

    def recv_video_stream(self, client_name, conn):
        while True:
            frame_data = protocol.Protocol.recv_bin(conn)
            try:
                received_frame = pickle.loads(frame_data)
                frame = cv2.imdecode(received_frame, cv2.IMREAD_COLOR)

                # Ensure the frame is not empty before storing it
                if frame is not None and frame.size > MIN_EXISTING_FRAME_SIZE:
                    with self.server.frames_lock:
                        self.server.frames[client_name] = frame
            except (pickle.UnpicklingError, ValueError) as e:
                print(f"[!] Error decoding frame from {client_name}: {e}")
                break

    def generate_and_send_grid(self):
        """Generate and broadcast video grid to clients in each meeting."""
        while True:
            with self.server.meetings_lock:
                for meeting_id, participants in self.server.meetings.items():
                    if not participants:
                        continue
                    room_frames = self.get_meeting_frames(participants)
                    if not room_frames:
                        continue
                    grid_frame = self.create_video_grid(room_frames)
                    serialized_grid = self.encode_grid_frame(grid_frame)
                    with self.server.recv_video_lock:
                        self.broadcast_grid_to_clients(
                            participants, serialized_grid)
            time.sleep(SLEEP_INTERVAL)

    def get_meeting_frames(self, participants):
        """Retrieve valid frames from participants in a meeting."""
        with self.server.frames_lock:
            return [self.server.frames[client] for client in participants if
                    client in self.server.frames and
                    self.server.frames[client] is not None]

    def encode_grid_frame(self, grid_frame):
        """Encode the grid frame into a serializable format."""
        _, encoded_grid = cv2.imencode('.jpg',
                                       grid_frame, [int(
                                        cv2.IMWRITE_JPEG_QUALITY),
                                           JPEG_QUALITY])
        return pickle.dumps(encoded_grid)

    def broadcast_grid_to_clients(self, participants, serialized_grid):
        """Send the serialized grid to all clients in the meeting."""
        for client_name in participants:
            if client_name in self.server.clients_recv_grid:
                try:
                    protocol.Protocol.send_bin(
                        self.server.clients_recv_grid[
                            client_name], serialized_grid)
                except Exception as e:
                    print(f"[!] Error sending grid to {client_name}: {e}")

    @staticmethod
    def create_video_grid(frames, grid_size=(GRID_ROWS, GRID_COLUMNS),
                          frame_size=(FRAME_WIDTH_SMALL, FRAME_HEIGHT_SMALL)):
        """Create a grid layout from a list of frames."""
        resized_frames = [cv2.resize(frame, frame_size) for frame in frames]
        grid_rows = []
        for i in range(IRRITATION_STARTER,
                       len(resized_frames), grid_size[COLUMN_INDEX]):
            row_frames = resized_frames[i:i + grid_size[COLUMN_INDEX]]
            while (len(row_frames) <
                   grid_size[COLUMN_INDEX]):  # Fill with black frames
                row_frames.append(np.zeros(
                    (frame_size[HEIGHT_INDEX],
                     frame_size[WIDTH_INDEX], COLOR_CHANNELS), dtype=np.uint8))
            grid_rows.append(cv2.hconcat(row_frames))
        return cv2.vconcat(grid_rows) if \
            grid_rows else np.zeros(
            (frame_size[HEIGHT_INDEX],
             frame_size[WIDTH_INDEX], COLOR_CHANNELS), dtype=np.uint8)
