import cv2
import mediapipe as mp
import time

from alerts import play_video, stop_video

mp_face_mesh = mp.solutions.face_mesh


class DoomScrollDetector:

    def __init__(self):
        self.head_down = False

        self.calibrating = True
        self.calibration_start = time.time()

        self.baseline_values = []
        self.baseline = None

    def start(self, callback=None):

        cap = cv2.VideoCapture(0)
        cv2.namedWindow("DoomScroller", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("DoomScroller", 700, 500)
        # Right side
        cv2.moveWindow("DoomScroller", 800, 100)

        with mp_face_mesh.FaceMesh(
            max_num_faces=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        ) as face_mesh:

            while True:

                success, frame = cap.read()

                if not success:
                    continue

                frame = cv2.flip(frame, 1)

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                results = face_mesh.process(rgb)

                if results.multi_face_landmarks:

                    landmarks = results.multi_face_landmarks[0].landmark

                    nose = landmarks[1]
                    chin = landmarks[152]

                    difference = chin.y - nose.y

                    # Live debugging
                    print(
                        f"Current Value: {difference:.3f}",
                        end="\r"
                    )

                    # ------------------------
                    # CALIBRATION
                    # ------------------------

                    if self.calibrating:

                        self.baseline_values.append(difference)

                        cv2.putText(
                            frame,
                            "Look Straight Ahead...",
                            (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 255, 255),
                            2
                        )

                        if time.time() - self.calibration_start > 2:

                            self.baseline = (
                                sum(self.baseline_values)
                                / len(self.baseline_values)
                            )

                            self.calibrating = False

                            print(
                                f"\nCalibration complete. "
                                f"Baseline = {self.baseline:.3f}"
                            )

                    else:

                        # Looking down lowers the value
                        threshold = self.baseline - 0.04

                        cv2.putText(
                            frame,
                            f"Value: {difference:.3f}",
                            (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 255, 0),
                            2
                        )

                        cv2.putText(
                            frame,
                            f"Threshold: {threshold:.3f}",
                            (20, 80),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (255, 255, 255),
                            2
                        )

                        # HEAD DOWN
                        if difference < threshold:

                            cv2.putText(
                                frame,
                                "HEAD DOWN",
                                (20, 120),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1,
                                (0, 0, 255),
                                2
                            )

                            if not self.head_down:

                                print("\n⬇️ HEAD DOWN")

                                self.head_down = True

                                play_video()

                                if callback:
                                    callback()

                        # HEAD UP
                        else:

                            cv2.putText(
                                frame,
                                "HEAD UP",
                                (20, 120),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1,
                                (0, 255, 0),
                                2
                            )

                            if self.head_down:

                                print("\n⬆️ HEAD UP")

                                self.head_down = False

                                stop_video()

                cv2.imshow("DoomScroller", frame)

                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    stop_video()
                    break

        cap.release()
        cv2.destroyAllWindows()