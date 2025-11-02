"""
Author: Tal Yossepowitch
Project: Zoom Project
File: Server side audio
"""
import numpy as np
import time
import protocol
from constants import *
import threading


class AudioHandle:
    def __init__(self, server):
        """Initialize the Audio class with access to the server's data."""
        self.server = server
        # Start the audio mixing and broadcasting thread
        self.audio_thread = (threading.Thread
                             (target=self.mix_and_broadcast_audio))
        self.audio_thread.daemon = True
        self.audio_thread.start()

    """ Audio functions """

    def recv_audio_stream(self, client_name, conn):
        """Receive audio packets from a client."""
        while True:
            try:
                audio_data = protocol.Protocol.recv_bin(conn)
                self.server.audio_packets[client_name] = audio_data
            except (ConnectionResetError, OSError):
                print(f"[!] Client terminated.")
                break

    def mix_audio(self, audio_packets):
        """Mix audio packets from all clients."""
        if not audio_packets:
            return b''

        # Convert each packet into numpy arrays (16-bit integers)
        audio_streams = [np.frombuffer(packet, dtype=np.int16)
                         for packet in audio_packets.values()]
        max_length = max(len(stream) for stream in audio_streams)
        padded_streams = [np.pad(stream,
                                 (PAD_WIDTH, max_length - len(stream)),
                                 mode=PAD_MODE) for stream in audio_streams]
        # Mix audio streams by averaging samples
        mixed_audio = np.mean(padded_streams, axis=MEAN_AXIS).astype(np.int16)
        # Normalize volume to prevent it from being too low
        mixed_audio = np.clip(mixed_audio *
                              VOLUME_MULTIPLIER, AUDIO_CLIP_MIN,
                              AUDIO_CLIP_MAX).astype(np.int16)
        # Return the mixed audio as bytes
        return mixed_audio.tobytes()

    def mix_and_broadcast_audio(self):
        """Mix and broadcast audio to clients in each meeting."""
        while True:
            with self.server.meetings_lock:
                for meeting_id, participants in self.server.meetings.items():
                    if not participants:
                        continue
                    room_audio = {client:
                                  self.server.audio_packets.get(
                                      client, b'') for
                                  client in participants}
                    if not any(room_audio.values()):
                        continue
                    with self.server.recv_audio_lock:
                        self.broadcast_mixed_audio(participants, room_audio)
            time.sleep(AUDIO_CHUNK_SIZE / AUDIO_RATE)

    def broadcast_mixed_audio(self, participants, room_audio):
        "send the audio to the relevant sockets"
        for client_name in participants:
            client_audio_copy = room_audio.copy()
            client_audio_copy.pop(client_name, None)
            mixed_audio = self.mix_audio(client_audio_copy)
            if client_name in self.server.clients_recv_audio:
                try:
                    protocol.Protocol.send_bin(
                        self.server.clients_recv_audio[
                            client_name], mixed_audio)
                except (ConnectionResetError, OSError):
                    print(f"[!] Client {client_name} terminated."
                          f" Removing from audio broadcast.")
                    del self.server.clients_recv_audio[
                        client_name]
                except Exception as e:
                    print(f"[!] Error sending audio "
                          f"to {client_name}: {e}")
                    del self.server.client.clients_recv_audio[
                        client_name]
