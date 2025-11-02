"""
Author: Tal Yossepowitch
Project: Zoom Project
File: Graphic user interface
"""
import wx
import cv2
import socket
from constants import *
from client import Client


class ClientGUI(wx.Frame):
    def __init__(self, parent, title):
        """Main constructor of the gui"""
        super(ClientGUI, self).__init__(parent, title=title, size=(800, 600))
        self.panel = wx.Panel(self)
        self.sizer = wx.BoxSizer(wx.VERTICAL)
        # Login Section
        self.name_label = wx.StaticText(self.panel, label="Enter Name:")
        self.sizer.Add(self.name_label, flag=wx.ALL, border=5)
        self.name_input = wx.TextCtrl(self.panel)
        self.sizer.Add(self.name_input, flag=wx.EXPAND | wx.ALL, border=5)
        self.meeting_label = wx.StaticText(
            self.panel, label="Enter Meeting ID:")
        self.sizer.Add(self.meeting_label, flag=wx.ALL, border=5)
        self.meeting_input = wx.TextCtrl(self.panel)
        self.sizer.Add(self.meeting_input, flag=wx.EXPAND | wx.ALL, border=5)
        self.connect_button = wx.Button(self.panel, label="Join Meeting")
        self.connect_button.Bind(wx.EVT_BUTTON, self.join_meeting)
        self.sizer.Add(self.connect_button, flag=wx.EXPAND | wx.ALL, border=5)
        # Leave Meeting Button
        self.leave_button = wx.Button(self.panel, label="Leave Meeting")
        self.leave_button.Bind(wx.EVT_BUTTON, self.leave_meeting)
        self.sizer.Add(self.leave_button, flag=wx.EXPAND | wx.ALL, border=5)
        self.panel.SetSizer(self.sizer)
        self.sizer.Layout()  # Ensure all widgets appear properly
        self.sizer.Fit(self.panel)
        self.Show()
        self.client = None
        self.joined = False

    def join_meeting(self, event):
        """Initiate the process of joining a meeting."""
        client_name, meeting_id = self.get_user_input()
        if not self.joined:
            if not client_name or not meeting_id:
                return
            if not self.connect_to_server(client_name):
                return
            if not self.join_attempt(client_name, meeting_id):
                return
            self.start_meeting(client_name)
            self.joined = True

    def get_user_input(self):
        """Retrieve and validate user input for joining a meeting."""
        client_name = self.name_input.GetValue()
        meeting_id = self.meeting_input.GetValue()
        if not client_name or not meeting_id:
            wx.MessageBox("Please enter your name and meeting ID",
                          "Error", wx.OK | wx.ICON_ERROR)
            return None, None
        return client_name, meeting_id

    def connect_to_server(self, client_name):
        """Initialize the client connection to the server."""
        try:
            self.client = Client(IP, PORT, client_name, self)
            return True
        except socket.error as e:
            wx.MessageBox(f"Connection error: {e}",
                          "Error", wx.OK | wx.ICON_ERROR)
            return False

    def join_attempt(self, client_name, meeting_id):
        """Send the join request to the server and handle the response."""
        response = self.client.send_join_request(client_name, meeting_id)
        if response.startswith(b"error: name already taken"):
            wx.MessageBox("This name is already taken in this meeting. "
                          "Please choose a different name.",
                          "Error", wx.OK | wx.ICON_ERROR)
            self.client.conn_recv_grid[SOCK].close()
            self.client.conn_recv_audio[SOCK].close()
            return False
        return True

    def start_meeting(self, client_name):
        """Start receiving and sending media streams after joining."""
        self.client.start_recv_grid(client_name)
        self.client.start_recv_audio(client_name)
        print("[*] Starting video and audio...")
        self.start_media(client_name)

    def start_media(self, client_name):
        """ start sending video and audio """
        if self.client:
            self.client.initiate_sending_conns(IP, PORT)
            self.client.start_sending_video(client_name)
            self.client.start_sending_audio(client_name)

    def leave_meeting(self, event):
        """Handles the client leaving the meeting."""
        client_name = self.name_input.GetValue()
        if not client_name:
            wx.MessageBox("You're not in a meeting!",
                          "Error", wx.OK | wx.ICON_ERROR)
            return
        # Send a "leave meeting" message to the server
        try:
            self.client.conn_recv_grid[SOCK].close()
            self.client.conn_recv_audio[SOCK].close()
            self.client.conn_send_video[SOCK].close()
            self.client.conn_send_audio[SOCK].close()
            # Stop all threads
            self.joined = False
            wx.MessageBox("You have left the meeting.",
                          "Meeting Left", wx.OK | wx.ICON_INFORMATION)
            cv2.destroyAllWindows()
        except Exception as e:
            print(f"[!] Error leaving the meeting: {e}")


if __name__ == '__main__':
    app = wx.App(False)
    frame = ClientGUI(None, "Zoom-Like Client")
    app.MainLoop()
