""" client constants file"""
import pyaudio

IP = '127.0.0.1'
PORT = 8820

""" protocol constants """
CHARACTERS_SIZE = 8
MIN_DATA_SIZE = 0
KEY = 1
SOCK = 0

"""methods constants"""
REFRESH_TIME = 1
HEX_VAL = 0xFF
DEFAULT_CAM_INT = 0
MAX_QUEUE_SIZE = 10
AUDIO_CHANNELS = 1
AUDIO_RATE = 44100  # Standard sample rate
AUDIO_CHUNK = 4096
AUDIO_CHUNK_SIZE = 4096
JPEG_QUALITY = 50  # Lower quality for faster transmission
FRAME_WIDTH = 320
FRAME_HEIGHT = 240
DEFAULT_SLEEP_TIME = 0.01  # Delay to control send rate
AUDIO_SLEEP_TIME = 0.001  # Minor timing adjustment for playback
DEFAULT_CAM_INDEX = 0  # Default camera index
COLOR_CHANNELS = 3
# Buffer settings
BUFFER_SIZE = 4096
AUDIO_BUFFER_SIZE = 10
SLEEP_TIME = 0.01

# Audio configuration
AUDIO_FORMAT = pyaudio.paInt16
CHANNELS = 1
SAMPLE_RATE = 44100
CHUNK_SIZE = 8192
