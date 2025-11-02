"""
Tal Yossepowitch - Zoom Project
Server side
"""
import threading
import protocol
import socket
from srvr import cipher
from constants import *
from video_handler import VideoHandle
from audio_handler import AudioHandle


class Server(object):
    def __init__(self, ip, port):
        """Main server constructor"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((ip, port))  # Bind to the IP and port
        self.server_socket.listen(CONNECTIONS_LISTENING)
        # Dictionary for managing multiple meetings
        self.meetings = {}  # {meeting_id: set(client_names)}
        self.client_meetings = {}  # {client_name: meeting_id}
        self.client_video = {}  # To store sending video sockets
        self.client_audio = {}  # To store sending audio sockets
        self.clients_recv_grid = {}  # To store recv grid sockets
        self.clients_recv_audio = {}  # To store recv audio sockets
        self.frames = {}  # Latest video frames
        self.audio_packets = {}  # Latest audio packets
        # Locks to prevent race conditions
        self.meetings_lock = threading.Lock()
        self.recv_video_lock = threading.Lock()
        self.recv_audio_lock = threading.Lock()
        self.send_video_lock = threading.Lock()
        self.send_audio_lock = threading.Lock()
        self.frames_lock = threading.Lock()
        self.video_handler = VideoHandle(self)
        self.audio_handler = AudioHandle(self)
        self.is_finished = {}
        self.is_finished_lock = threading.Lock()

    def handle_clients(self):
        """Threading function to accept clients."""
        while True:
            try:
                client_socket, client_address = self.server_socket.accept()
                print(f"[*] Connection accepted from {client_address}")
                client_thread = (threading.Thread
                                 (target=self.handle_single_client,
                                  args=(client_socket,)))
                client_thread.start()
            except Exception as e:
                print(f"[!] Error accepting client: {e}")
                break

    def handle_single_client(self, current_client_socket):
        """Handle a single client connection."""
        data = b""
        conn = None
        client_name = ""
        try:
            key = cipher.Cipher.recv_send_key((current_client_socket, None))
            conn = (current_client_socket, key)
            while self.is_finished.get(client_name) is not True:
                data = protocol.Protocol.recv_bin(conn)
                if not data:
                    self.handle_leave_meeting(conn, data)
                    break
                if data.startswith(b"join meeting"):
                    client_name = self.handle_join_meeting(conn, data)
                elif data.startswith(b"receiving grid"):
                    self.handle_receiving_grid(conn, data)
                elif data.startswith(b"sending video"):
                    self.handle_sending_video(conn, data)
                elif data.startswith(b"receiving audio"):
                    self.handle_receiving_audio(conn, data)
                elif data.startswith(b"sending audio"):
                    self.handle_sending_audio(conn, data)
        except (ConnectionResetError, OSError):
            print(f"[!] Client socket terminated.")
        except Exception as e:
            print(f"[!] Error handling client: {e}")
        finally:
            self.handle_leave_meeting(conn, data)

    def handle_join_meeting(self, conn, data):
        """Process client request to join a meeting."""
        client_name, meeting_id = self.get_name_and_meeting(data)
        if not (self.add_client_to_meeting(
                client_name, meeting_id, conn)):
            return
        print(f"[*] {client_name} joined meeting {meeting_id}")
        return client_name

    def handle_receiving_grid(self, conn, data):
        """Assign a client socket to receive the video grid."""
        client_name = self.get_name_from_data(data)
        print(f"[*] {client_name} receiving socket identified")
        with self.recv_video_lock:
            self.clients_recv_grid[client_name] = conn

    def handle_sending_video(self, conn, data):
        """Assign a client socket to send video and start receiving it."""
        client_name = self.get_name_from_data(data)
        print(f"[*] {client_name} started sending video.")
        with self.send_video_lock:
            self.client_video[client_name] = conn
        self.video_handler.recv_video_stream(client_name, conn)

    def handle_receiving_audio(self, conn, data):
        """Assign a client socket to receive audio."""
        client_name = self.get_name_from_data(data)
        print(f"[*] {client_name} started receiving audio.")
        with self.recv_audio_lock:
            self.clients_recv_audio[client_name] = conn

    def handle_sending_audio(self, conn, data):
        """Assign a client socket to send audio and start receiving it."""
        client_name = self.get_name_from_data(data)
        print(f"[*] {client_name} started sending audio.")
        with self.send_audio_lock:
            self.client_audio[client_name] = conn
        self.audio_handler.recv_audio_stream(client_name, conn)

    def handle_leave_meeting(self, conn, data):
        """Process a client leaving the meeting and remove their last frame."""
        client_name = self.get_name_from_data(data)
        with self.is_finished_lock:
            self.is_finished[client_name] = True
        with self.meetings_lock:
            meeting_id = self.client_meetings.get(client_name)
            if meeting_id and client_name in self.meetings.get(
                    meeting_id, set()):
                print(f"[*] {client_name} left meeting {meeting_id}")
                # Remove client from the meeting set
                self.meetings[meeting_id].discard(client_name)
                del self.client_meetings[client_name]
                # Remove client sockets
                self.remove_client_sockets(client_name)
                # Remove last video frame from the grid
                with self.frames_lock:
                    if client_name in self.frames:
                        del self.frames[client_name]
                # Delete empty meetings
                if not self.meetings[meeting_id]:
                    del self.meetings[meeting_id]

    def remove_client_sockets(self, client_name):
        with self.send_video_lock:
            current_conn = self.client_video.get(client_name)
            if current_conn is not None:
                self.client_video.pop(client_name, None)
                current_conn[SOCK].close()
        with self.send_audio_lock:
            current_conn = self.client_audio.get(client_name)
            if current_conn is not None:
                self.client_audio.pop(client_name, None)
                current_conn[SOCK].close()
        with self.recv_video_lock:
            current_conn = self.clients_recv_grid.get(client_name)
            if current_conn is not None:
                self.clients_recv_grid.pop(client_name, None)
                current_conn[SOCK].close()
        with self.recv_audio_lock:
            current_conn = self.clients_recv_audio.get(client_name)
            if current_conn is not None:
                self.clients_recv_audio.pop(client_name, None)
                current_conn[SOCK].close()

    def get_name_and_meeting(self, data):
        """Extract client name and meeting ID from received data."""
        try:
            decoded_data = data.decode().strip()
            parts = decoded_data.split(" ")

            if len(parts) < 3:
                print(f"[!] Invalid meeting join request: {decoded_data}")
                return None, None

            # Example message: "join meeting <meeting_id> <client_name>"
            meeting_id = parts[2]  # Extract meeting ID
            client_name = parts[3]  # Extract client name

            return client_name, meeting_id

        except Exception as e:
            print(f"[!] Error extracting meeting ID and client name: {e}")
            return None, None

    def add_client_to_meeting(self, client_name, meeting_id, conn):
        """Register a client to a specific meeting
        and prevent duplicate names within
         the same meeting."""
        with self.meetings_lock:
            if meeting_id not in self.meetings:
                self.meetings[meeting_id] = set()

            # Check if the name is already taken in this meeting
            if any(client_name in clients for clients
                   in self.meetings.values()):
                print(f"[!] Name '{client_name}' is"
                      f" already taken."
                      f" Rejecting connection.")
                protocol.Protocol.send_bin(conn, b"error: name already taken")
                conn[SOCK].close()
                return False  # Indicate failure
            else:
                protocol.Protocol.send_bin(conn, b"name is valid")

            # If the client was in another meeting, remove them
            old_meeting = self.client_meetings.get(client_name)
            if old_meeting:
                self.meetings[old_meeting].discard(client_name)

            # Now add the client only after all checks have passed
            self.meetings[meeting_id].add(client_name)
            self.client_meetings[client_name] = meeting_id
            with self.is_finished_lock:
                self.is_finished[client_name] = False
            return True  # Indicate success

    @staticmethod
    def get_name_from_data(data):
        """Extract client name from message."""
        words = data.decode().split()
        return " ".join(words[CLIENT_INDEX:])


def main():
    server = Server(LOCAL_IP, PORT)
    print("[*] Server is running...")
    server.handle_clients()


if __name__ == '__main__':
    main()
