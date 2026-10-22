"""90-minute interview countdown with warnings at 45, 15 and 5 minutes left.

    python3 timer.py
"""
import argparse
import sys
import time

WARNINGS = {
    45 * 60: "45 minutes left. Part 1 should be passing and cleaned up by now.",
    15 * 60: "15 minutes left. Wrap up the current part; leave time to tidy.",
    5 * 60: "5 minutes left. Stop adding features. Make sure it runs.",
}


def fmt(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def countdown(total):
    start = time.monotonic()
    warned = set()
    try:
        while True:
            left = total - (time.monotonic() - start)
            for mark, message in WARNINGS.items():
                if left <= mark and mark not in warned and mark < total:
                    warned.add(mark)
                    sys.stdout.write(f"\r\a>>> {message}\n")
            if left <= 0:
                sys.stdout.write("\r\a\a\aTIME'S UP. Pens down.          \n")
                return
            sys.stdout.write(f"\rTime left: {fmt(left)}  (Ctrl+C to stop) ")
            sys.stdout.flush()
            time.sleep(min(1.0, max(left, 0.05)))
    except KeyboardInterrupt:
        elapsed = time.monotonic() - start
        sys.stdout.write(f"\nStopped after {fmt(elapsed)}.\n")


def main():
    parser = argparse.ArgumentParser(description="Interview countdown timer.")
    parser.add_argument("--minutes", type=float, default=90, help="length in minutes (default 90)")
    args = parser.parse_args()
    print(f"Starting {args.minutes:g}-minute timer.")
    countdown(args.minutes * 60)


if __name__ == "__main__":
    main()
