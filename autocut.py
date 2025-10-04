#!/usr/bin/env python3
"""
AutoCut - A video silence removal tool

This script automatically detects and removes silent segments from videos
that last at least 0.10 seconds, along with their corresponding frames.
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path
import numpy as np
import librosa
from moviepy import VideoFileClip, concatenate_videoclips
from scipy.io import wavfile
from scipy.signal import find_peaks


def detect_silence(audio_file, silence_threshold=0.01, min_silence_duration=0.1):
    """
    Detect silent segments in audio file.
    
    Args:
        audio_file (str): Path to audio file
        silence_threshold (float): Amplitude threshold for silence detection
        min_silence_duration (float): Minimum duration of silence to detect (seconds)
    
    Returns:
        list: List of tuples (start_time, end_time) for silent segments
    """
    # Load audio file
    sample_rate, audio_data = wavfile.read(audio_file)
    
    # Convert to mono if stereo
    if len(audio_data.shape) > 1:
        audio_data = np.mean(audio_data, axis=1)
    
    # Normalize audio data
    audio_data = audio_data.astype(np.float32)
    if np.max(np.abs(audio_data)) > 0:
        audio_data = audio_data / np.max(np.abs(audio_data))
    
    # Calculate RMS energy in small windows
    window_size = int(sample_rate * 0.01)  # 10ms windows
    hop_size = window_size // 2
    
    rms_energy = []
    for i in range(0, len(audio_data) - window_size, hop_size):
        window = audio_data[i:i + window_size]
        rms = np.sqrt(np.mean(window ** 2))
        rms_energy.append(rms)
    
    rms_energy = np.array(rms_energy)
    
    # Find silent segments
    silent_frames = rms_energy < silence_threshold
    
    # Convert frame indices to time
    time_per_frame = hop_size / sample_rate
    
    # Find continuous silent segments
    silent_segments = []
    in_silence = False
    silence_start = 0
    
    for i, is_silent in enumerate(silent_frames):
        if is_silent and not in_silence:
            # Start of silence
            in_silence = True
            silence_start = i * time_per_frame
        elif not is_silent and in_silence:
            # End of silence
            in_silence = False
            silence_end = i * time_per_frame
            silence_duration = silence_end - silence_start
            
            if silence_duration >= min_silence_duration:
                silent_segments.append((silence_start, silence_end))
    
    # Handle case where silence continues to end of audio
    if in_silence:
        silence_end = len(silent_frames) * time_per_frame
        silence_duration = silence_end - silence_start
        if silence_duration >= min_silence_duration:
            silent_segments.append((silence_start, silence_end))
    
    return silent_segments


def extract_audio_from_video(video_file, audio_file):
    """
    Extract audio from video file and save as WAV.
    
    Args:
        video_file (str): Path to input video file
        audio_file (str): Path to output audio file
    """
    video = VideoFileClip(video_file)
    audio = video.audio
    
    if audio is None:
        raise ValueError("No audio track found in the video file")
    
    audio.write_audiofile(audio_file)
    audio.close()
    video.close()


def create_cut_video(input_video, silent_segments, output_video):
    """
    Create a new video with silent segments removed.
    
    Args:
        input_video (str): Path to input video file
        silent_segments (list): List of (start, end) tuples for silent segments
        output_video (str): Path to output video file
    """
    video = VideoFileClip(input_video)
    
    # Create clips by removing silent segments
    clips = []
    current_time = 0
    
    for silence_start, silence_end in silent_segments:
        # Add the segment before silence
        if current_time < silence_start:
            clips.append(video.subclipped(current_time, silence_start))
        
        # Update current time to after silence
        current_time = silence_end
    
    # Add the final segment if there's content after the last silence
    if current_time < video.duration:
        clips.append(video.subclipped(current_time, video.duration))
    
    if not clips:
        # If all content was silent, create a very short clip
        clips.append(video.subclipped(0, 0.1))
    
    # Concatenate all clips
    final_video = concatenate_videoclips(clips)
    
    # Write the final video
    final_video.write_videofile(
        output_video,
        codec='libx264',
        audio_codec='aac'
    )
    
    # Clean up
    final_video.close()
    video.close()
    
    for clip in clips:
        clip.close()


def main():
    parser = argparse.ArgumentParser(
        description="Remove silent segments from video files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python autocut.py input.mp4
  python autocut.py input.mp4 -o output.mp4
  python autocut.py input.mp4 --threshold 0.005 --min-duration 0.2
        """
    )
    
    parser.add_argument(
        'input_video',
        help='Input video file path'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output video file path (default: input_autocut.mp4)'
    )
    
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.01,
        help='Silence threshold (0.0-1.0, default: 0.01)'
    )
    
    parser.add_argument(
        '--min-duration',
        type=float,
        default=0.1,
        help='Minimum silence duration in seconds (default: 0.1)'
    )
    
    parser.add_argument(
        '--keep-temp',
        action='store_true',
        help='Keep temporary audio files'
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input_video):
        print(f"Error: Input video file '{args.input_video}' not found")
        sys.exit(1)
    
    # Set output file path
    if args.output:
        output_video = args.output
    else:
        input_path = Path(args.input_video)
        output_video = str(input_path.parent / f"{input_path.stem}_autocut{input_path.suffix}")
    
    print(f"Processing video: {args.input_video}")
    print(f"Output will be saved to: {output_video}")
    print(f"Silence threshold: {args.threshold}")
    print(f"Minimum silence duration: {args.min_duration}s")
    
    # Create temporary directory for audio extraction
    with tempfile.TemporaryDirectory() as temp_dir:
        audio_file = os.path.join(temp_dir, "extracted_audio.wav")
        
        try:
            # Extract audio from video
            print("Extracting audio from video...")
            extract_audio_from_video(args.input_video, audio_file)
            
            # Detect silent segments
            print("Detecting silent segments...")
            silent_segments = detect_silence(
                audio_file,
                silence_threshold=args.threshold,
                min_silence_duration=args.min_duration
            )
            
            if not silent_segments:
                print("No silent segments found. Video will be copied as-is.")
                # Copy original video to output
                import shutil
                shutil.copy2(args.input_video, output_video)
            else:
                print(f"Found {len(silent_segments)} silent segments:")
                total_silence = 0
                for i, (start, end) in enumerate(silent_segments):
                    duration = end - start
                    total_silence += duration
                    print(f"  {i+1}: {start:.2f}s - {end:.2f}s (duration: {duration:.2f}s)")
                
                print(f"Total silence to remove: {total_silence:.2f}s")
                
                # Create cut video
                print("Creating cut video...")
                create_cut_video(args.input_video, silent_segments, output_video)
            
            print(f"Processing complete! Output saved to: {output_video}")
            
        except Exception as e:
            print(f"Error processing video: {str(e)}")
            sys.exit(1)
        
        # Optionally keep temp files for debugging
        if args.keep_temp:
            temp_output = f"{output_video}_temp_audio.wav"
            import shutil
            shutil.copy2(audio_file, temp_output)
            print(f"Temporary audio file saved to: {temp_output}")


if __name__ == "__main__":
    main()
