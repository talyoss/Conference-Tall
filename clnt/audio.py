"""
Author: Tal Yossepowitch
Project: Zoom Project
File: Client-Side Methods
"""
import protocol
from constants import *
import pyaudio


class Audio(object):
    p = pyaudio.PyAudio()

    @staticmethod
    def send_audio(conn):
        """Capture and send raw audio data."""
        stream = Audio.p.open(format=AUDIO_FORMAT,
                              channels=AUDIO_CHANNELS,
                              rate=AUDIO_RATE,
                              input=True,
                              frames_per_buffer=AUDIO_CHUNK_SIZE)
        try:
            while True:
                audio_data = stream.read(AUDIO_CHUNK_SIZE,
                                         exception_on_overflow=False)
                protocol.Protocol.send_bin(conn, audio_data)
                # Calculate sleep time based on actual audio chunk duration
        except Exception:
            print("[!] Audio connection closed. Exiting...")
            exit()  # Exit the client gracefully
        finally:
            stream.stop_stream()
            stream.close()

    @staticmethod
    def recv_audio(conn):
        """Receive and play raw audio data."""
        stream = Audio.p.open(format=AUDIO_FORMAT,
                              channels=AUDIO_CHANNELS,
                              rate=AUDIO_RATE,
                              output=True,
                              frames_per_buffer=AUDIO_CHUNK_SIZE)
        try:
            while True:
                audio_data = protocol.Protocol.recv_bin(conn)
                if audio_data:
                    stream.write(audio_data)
        except Exception:
            print("[!] Connection closed.")
        finally:
            stream.stop_stream()
            stream.close()
