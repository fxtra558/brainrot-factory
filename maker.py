import sys
import os
from yt_dlp import YoutubeDL
from moviepy.editor import VideoFileClip, clips_array
import random

# Get arguments from GitHub Action
if len(sys.argv) < 2:
    print("Error: No URL provided")
    sys.exit(1)

YOUTUBE_URL = sys.argv[1]
START_TIME = int(sys.argv[2]) if len(sys.argv) > 2 else 0
DURATION = 60 # Fixed to 60 seconds for Shorts

def download_video(url):
    print(f"Downloading: {url}")
    ydl_opts = {
        'format': 'best[ext=mp4]',
        'outtmpl': 'input_video.mp4',
        'quiet': True
    }
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "input_video.mp4"

def make_brainrot():
    try:
        # 1. Download
        input_path = download_video(YOUTUBE_URL)
        
        # 2. Process Top Clip
        clip_top = VideoFileClip(input_path)
        
        # Cut segment
        if START_TIME + DURATION > clip_top.duration:
            final_duration = clip_top.duration - START_TIME
        else:
            final_duration = DURATION
            
        clip_top = clip_top.subclip(START_TIME, START_TIME + final_duration)
        
        # Resize/Crop Top (Target 1080px width)
        clip_top = clip_top.resize(width=1080)
        
        # Crop height to 960 (half of 1920)
        if clip_top.h > 960:
            clip_top = clip_top.crop(y1=(clip_top.h/2)-480, y2=(clip_top.h/2)+480)
        else:
            clip_top = clip_top.resize(height=960)
            clip_top = clip_top.crop(x1=(clip_top.w/2)-540, x2=(clip_top.w/2)+540)

        # 3. Process Bottom Clip (Gameplay)
        if os.path.exists("gameplay.mp4"):
            clip_bottom = VideoFileClip("gameplay.mp4")
            
            # Loop if needed
            if clip_bottom.duration < final_duration:
                clip_bottom = clip_bottom.loop(duration=final_duration)
            
            # Random Start
            max_start = clip_bottom.duration - final_duration
            if max_start > 0:
                r_start = random.uniform(0, max_start)
                clip_bottom = clip_bottom.subclip(r_start, r_start + final_duration)
            else:
                clip_bottom = clip_bottom.subclip(0, final_duration)
                
            # Resize Bottom
            clip_bottom = clip_bottom.resize(width=1080)
            clip_bottom = clip_bottom.crop(x1=(clip_bottom.w/2)-540, x2=(clip_bottom.w/2)+540)
            clip_bottom = clip_bottom.resize(height=960)
        else:
            print("Warning: gameplay.mp4 not found, mirroring top clip")
            clip_bottom = clip_top.fx(lambda c: c.margin(0)).rotate(180)

        # 4. Stack
        final_clip = clips_array([[clip_top], [clip_bottom]])
        
        # 5. Render
        output_file = "result_video.mp4"
        final_clip.write_videofile(output_file, codec="libx264", audio_codec="aac", preset="ultrafast")
        print(f"Done! Saved to {output_file}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    make_brainrot()
