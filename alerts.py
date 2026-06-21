import subprocess
import os
import time

video_open = False

VIDEO_PATH = os.path.abspath("assets/reminder.mp4")


def play_video():
    global video_open

    if video_open:
        return

    if not os.path.exists(VIDEO_PATH):
        print("Video not found")
        return

    # Open video in QuickTime
    subprocess.Popen([
        "open",
        "-a",
        "QuickTime Player",
        VIDEO_PATH
    ])

    time.sleep(1)

    # Play video
    subprocess.run([
        "osascript",
        "-e",
        'tell application "QuickTime Player" to play front document'
    ])

    video_open = True


def stop_video():
    global video_open

    if not video_open:
        return

    # STOP + CLOSE WINDOW (IMPORTANT PART)
    subprocess.run([
        "osascript",
        "-e",
        'tell application "QuickTime Player" to close front document saving no'
    ])

    video_open = False


def update_video_state(is_head_down: bool):
    # HEAD DOWN → SHOW VIDEO
    if is_head_down:
        play_video()
    else:
        stop_video()