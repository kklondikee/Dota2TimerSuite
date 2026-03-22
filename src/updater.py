import requests
import threading
from PyQt5.QtCore import QObject, pyqtSignal

class UpdateChecker(QObject):
    update_available = pyqtSignal(str)  # сигнал с URL для скачивания

    def __init__(self, current_version, repo_owner, repo_name):
        super().__init__()
        self.current_version = current_version
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        self.latest_version = None
        self.download_url = None

    def check(self):
        """Запускает проверку в отдельном потоке."""
        thread = threading.Thread(target=self._check_thread, daemon=True)
        thread.start()

    def _check_thread(self):
        try:
            # Запрос к GitHub API для получения последнего релиза
            url = f"https://api.github.com/repos/{self.repo_owner}/{self.repo_name}/releases/latest"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                latest = data.get("tag_name", "").lstrip("v")
                if latest > self.current_version:
                    self.latest_version = latest
                    self.download_url = data.get("html_url")
                    self.update_available.emit(self.download_url)
        except Exception as e:
            print(f"Update check failed: {e}")