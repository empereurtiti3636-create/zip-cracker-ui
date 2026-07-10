import zipfile
import threading
import time

from config import INTENSITY_DELAYS
from core import get_smallest_file, try_password


class AttackTask:
    """
    Lance l'attaque dans un thread séparé.
    Communique avec l'UI via des callbacks.
    """

    def __init__(self, zip_path, dico_path, intensity,
                 on_progress, on_found, on_not_found, on_error):
        self.zip_path   = zip_path
        self.dico_path  = dico_path
        self.intensity  = intensity
        self.on_progress  = on_progress   # (tried, speed)
        self.on_found     = on_found       # (password, tried, elapsed)
        self.on_not_found = on_not_found   # ()
        self.on_error     = on_error       # (message)

        self._running = False
        self._thread  = None

    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _run(self):
        delay       = INTENSITY_DELAYS.get(self.intensity, 0)
        start_time  = time.time()
        tried       = 0

        try:
            target = get_smallest_file(self.zip_path)

            with zipfile.ZipFile(self.zip_path, "r") as zf:
                with open(self.dico_path, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if not self._running:
                            return

                        word = line.strip()
                        if not word:
                            continue

                        tried += 1

                        if tried % 100 == 0:
                            elapsed = time.time() - start_time or 1
                            self.on_progress(tried, int(tried / elapsed))

                        if delay:
                            time.sleep(delay)

                        if try_password(zf, target, word):
                            elapsed = time.time() - start_time
                            self.on_found(word, tried, elapsed)
                            return

            self.on_not_found()

        except FileNotFoundError as e:
            self.on_error(f"Fichier manquant : {e.filename}")
        except Exception as e:
            self.on_error(str(e))
