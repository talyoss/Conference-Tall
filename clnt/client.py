"""
Author: Tal Yossepowitch
zoom project
client side
"""

import socket
import protocol
import threading
from clnt import video
from clnt import audio
from clnt import cipher


class Client(object):
    def __init__(self, ip, port, client_name, gui_instance):
        """Main constructor to initialize client sockets and threads."""
        try:
            self.gui = gui_instance
            # Initialize Video Sockets
            self.conn_recv_grid = None
            self.conn_send_video = None
            self.recv_grid_thread = None
            self.send_video_thread = None

            # Initialize Audio Sockets
            self.conn_recv_audio = None
            self.conn_send_audio = None
            self.recv_audio_thread = None
            self.send_audio_thread = None
            # Step 1: Initiate and connect receiving socket for the grid
            self.initiate_recv_conns(ip, port)

            print("[*] Connected to server and ready.")
        except socket.error as e:
            print(f"[!] Failed to connect: {e}")
            exit()

    def initiate_recv_conns(self, ip, port):
        """ initiate the sockets """
        self.conn_recv_grid = self.create_conn_and_socket(ip, port)
        self.conn_recv_audio = self.create_conn_and_socket(ip, port)

    def initiate_sending_conns(self, ip, port):
        """ initiate sending tuples"""
        self.conn_send_video = self.create_conn_and_socket(ip, port)
        self.conn_send_audio = self.create_conn_and_socket(ip, port)

    def create_conn_and_socket(self, ip, port):
        """ create tuples that contain keys and sockets"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((ip, port))
        key = cipher.Cipher.send_recv_key((sock, None))
        conn = (sock, key)
        return conn

    def start_recv_grid(self, client_name):
        """Start a thread to receive the grid layout."""
        protocol.Protocol.send_bin(self.conn_recv_grid,
                                   b"receiving grid " +
                                   client_name.encode())
        self.recv_grid_thread = (threading.Thread
                                 (target=video.Video().recv_grid,
                                  args=(self.conn_recv_grid,)))
        self.recv_grid_thread.start()

    def start_recv_audio(self, client_name):
        """Receive mixed audio from the server."""
        protocol.Protocol.send_bin(self.conn_recv_audio,
                                   b"receiving audio " + client_name.encode())
        self.recv_audio_thread = (threading.Thread
                                  (target=audio.Audio.recv_audio,
                                   args=(self.conn_recv_audio,)))
        self.recv_audio_thread.start()

    def start_sending_video(self, client_name):
        """sending video socket thread"""
        (protocol.Protocol.send_bin
         (self.conn_send_video, b"sending video " + client_name.encode()))
        self.send_video_thread = \
            (threading.Thread(target=video.Video.send_video,
                              args=(self.conn_send_video,)))
        self.send_video_thread.start()

    def start_sending_audio(self, client_name):
        """Send audio captured from the microphone."""
        protocol.Protocol.send_bin(self.conn_send_audio,
                                   b"sending audio " + client_name.encode())
        self.send_audio_thread = (threading.Thread
                                  (target=audio.Audio.send_audio,
                                   args=(self.conn_send_audio,)))
        self.send_audio_thread.start()

    def send_join_request(self, client_name, meeting_id):
        join_command = f"join meeting {meeting_id} {client_name}".encode()
        protocol.Protocol.send_bin(self.conn_recv_grid, join_command)
        response = protocol.Protocol.recv_bin(self.conn_recv_grid)
        return response


def main():
    """Main function to operate Client class"""


if __name__ == '__main__':
    main()
