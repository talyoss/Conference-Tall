"""
Author: Tal Yossepowitch
zoom project
client side
"""
from constants import *
import my_aes


class Protocol(object):

    @staticmethod
    def recv_bin(conn):
        """Recv_bin function represents the receive protocol for
         receiving binary data on the server side."""
        bytes = CHARACTERS_SIZE
        total_size = b""
        # loop to calculate the size of the message
        while bytes > MIN_DATA_SIZE:
            current_size = conn[SOCK].recv(bytes)
            bytes -= len(current_size)
            total_size += current_size
        data_size = int(total_size.decode())
        total_data = b''
        # loop to read all the message
        while data_size > MIN_DATA_SIZE:
            current_data = conn[SOCK].recv(data_size)
            data_size -= len(current_data)
            total_data += current_data
        if conn[KEY] is not None:
            total_data = my_aes.AESCipher.decrypt(conn[KEY], total_data)
        return total_data

    @staticmethod
    def send_bin(conn, data):
        """Send_bin function represents the send
         protocol for transmitting binary data."""
        if conn[KEY] is not None:
            data = my_aes.AESCipher.encrypt(conn[KEY], data)
        data_size = len(data)
        # Ensure it's 8 characters long
        string_size = str(data_size).zfill(CHARACTERS_SIZE)
        encoded_size = string_size.encode()  # Convert the size to bytes
        conn[SOCK].send(encoded_size + data)
