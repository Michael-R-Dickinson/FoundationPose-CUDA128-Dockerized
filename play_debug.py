#!/usr/bin/env python3
"""Play back debug/track_vis frames at real-time speed using frame timestamps."""
import argparse, glob, os, cv2
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument('--dir', default='debug/track_vis')
parser.add_argument('--speed', type=float, default=1.0, help='Playback speed multiplier')
parser.add_argument('--scale', type=float, default=2.5, help='Display scale multiplier')
args = parser.parse_args()

files = sorted(glob.glob(os.path.join(args.dir, '*.png')))
if not files:
    raise SystemExit(f'No PNGs found in {args.dir}')

# Extract nanosecond timestamps from filenames to compute real inter-frame delays
timestamps = [int(os.path.splitext(os.path.basename(f))[0]) for f in files]

print(f'{len(files)} frames  |  speed {args.speed}x  |  scale {args.scale}x  |  press Q to quit')
cv2.namedWindow('FoundationPose', cv2.WINDOW_NORMAL)

for i, (f, ts) in enumerate(zip(files, timestamps)):
    img = cv2.imread(f)
    if args.scale != 1.0:
        img = cv2.resize(img, None, fx=args.scale, fy=args.scale, interpolation=cv2.INTER_NEAREST)
    cv2.imshow('FoundationPose', img)

    if i + 1 < len(timestamps):
        dt_ms = (timestamps[i + 1] - ts) / 1e6 / args.speed
        dt_ms = int(np.clip(dt_ms, 1, 1000))
    else:
        dt_ms = 500

    if cv2.waitKey(dt_ms) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()
