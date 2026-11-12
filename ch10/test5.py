from picamera2 import Picamera2
import cv2

picam = Picamera2()
picam.configure(picam.create_preview_configuration())
picam.start()


while True:
    frame = picam.capture_array()
    cv2.imshow("Picam Live", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    
picam.stop()
picam.close()
cv2.destroyAllWindows()
