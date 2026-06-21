from detector import DoomScrollDetector


def trigger():
    print("🚨 DOOMSCROLL DETECTED")


if __name__ == "__main__":
    detector = DoomScrollDetector()
    detector.start(trigger)