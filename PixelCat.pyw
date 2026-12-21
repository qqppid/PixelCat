import os, sys, traceback

if getattr(sys, "frozen", False):
    LOG_DIR = os.path.join(os.environ.get("APPDATA", os.path.dirname(sys.executable)), "PixelCat")
else:
    LOG_DIR = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, LOG_DIR)
try:
    import pixelcat
    pixelcat.main()
except Exception:
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(os.path.join(LOG_DIR, "crash.log"), "a", encoding="utf-8") as f:
        f.write(traceback.format_exc())
