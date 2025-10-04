# AutoCut - Video Silence Removal Tool

AutoCut is a Python script that automatically detects and removes silent segments from video files that last at least 0.10 seconds (configurable), along with their corresponding frames.

## Features

- **Automatic silence detection**: Uses audio analysis to identify silent segments
- **Configurable thresholds**: Adjustable silence threshold and minimum duration
- **Video processing**: Removes both audio and video frames for silent segments
- **Multiple formats**: Supports various video formats (MP4, AVI, MOV, etc.)
- **Command-line interface**: Easy to use with customizable options

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python autocut.py input_video.mp4
```

This will create an output file named `input_video_autocut.mp4` with silent segments removed.

### Advanced Usage

```bash
python autocut.py input_video.mp4 -o output_video.mp4 --threshold 0.005 --min-duration 0.2
```

### Command-line Options

- `input_video`: Path to the input video file (required)
- `-o, --output`: Output video file path (default: input_autocut.mp4)
- `--threshold`: Silence threshold (0.0-1.0, default: 0.01)
- `--min-duration`: Minimum silence duration in seconds (default: 0.1)
- `--keep-temp`: Keep temporary audio files for debugging

## How It Works

1. **Audio Extraction**: The script extracts the audio track from the video file
2. **Silence Detection**: Analyzes the audio using RMS energy calculation in small time windows
3. **Segment Identification**: Identifies continuous silent segments that meet the minimum duration threshold
4. **Video Processing**: Creates a new video by concatenating only the non-silent segments
5. **Output**: Saves the processed video with silent segments removed

## Examples

### Remove silences longer than 0.1 seconds (default)
```bash
python autocut.py my_video.mp4
```

### Remove silences longer than 0.2 seconds with custom output
```bash
python autocut.py my_video.mp4 -o clean_video.mp4 --min-duration 0.2
```

### Use more sensitive silence detection
```bash
python autocut.py my_video.mp4 --threshold 0.005
```

## Requirements

- Python 3.7+
- moviepy
- librosa
- numpy
- scipy

## Notes

- The script preserves the original video quality and codec settings
- Processing time depends on video length and complexity
- Large video files may require significant memory and processing time
- The script automatically handles videos without audio tracks by reporting an error

## Troubleshooting

### Common Issues

1. **"No audio track found"**: The input video doesn't contain an audio track
2. **Memory errors**: Try processing shorter video segments or increase system memory
3. **Codec issues**: Ensure you have the necessary codecs installed (usually handled by moviepy)

### Performance Tips

- For very long videos, consider splitting them into smaller segments first
- Use SSD storage for better I/O performance
- Close other applications to free up system resources

## License

This script is provided as-is for educational and personal use.
