""" Server constants file"""
CONNECTIONS_LISTENING = 10
CLIENT_NAME_LOC = 1
LOCAL_IP = "0.0.0.0"
PORT = 8820
AUDIO_CHUNK_SIZE = 4096
AUDIO_RATE = 44100
""" protocol constants """
CHARACTERS_SIZE = 8
MIN_DATA_SIZE = 0
# Grid Configuration
GRID_ROWS = 2               # Number of rows in the grid
GRID_COLUMNS = 2            # Number of columns in the grid

# Frame Configuration
FRAME_WIDTH_SMALL = 320     # Width of each frame in pixels
FRAME_HEIGHT_SMALL = 240    # Height of each frame in pixels
MIN_FRAME_SIZE = 0

# Color Configuration
COLOR_CHANNELS = 3          # Number of color channels (e.g., RGB/BGR)

# Tuple Indexes
COLUMN_INDEX = 1            # Index for columns in grid_size tuple
HEIGHT_INDEX = 1            # Index for height in frame_size tuple
WIDTH_INDEX = 0             # Index for width in frame_size tuple
# Audio Normalization and Mixing Constants
AUDIO_CLIP_MAX = 32767       # Maximum value for 16-bit audio
AUDIO_CLIP_MIN = -32768      # Minimum value for 16-bit audio
VOLUME_MULTIPLIER = 2        # Multiplier for volume normalization
PAD_MODE = 'constant'        # Padding mode for numpy.pad
PAD_WIDTH = 0
MEAN_AXIS = 0
IRRITATION_STARTER = 0
SOCK = 0
KEY = 1
ID = 2
NAME_LOC = 3
CLIENT_INDEX = 2

JPEG_QUALITY = 50  # JPEG compression quality
MIN_EXISTING_FRAME_SIZE = 0
FPS = 30           # Frames per second
SLEEP_INTERVAL = 1 / FPS  # Time interval between iterations
DEFAULT_JPEG_QUALITY = 50  # Compression quality for JPEG (0-100)
FRAME_RATE = 30
# audio
PADDING_BEFORE = 0
PADDING_AFTER = 0
