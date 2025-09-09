import os
import urllib.parse
from http.server import SimpleHTTPRequestHandler


class RecursiveFileHandler(SimpleHTTPRequestHandler):
    """Simple HTTP request handler with directory traversal protection."""

    def __init__(self, *args, directory=None, **kwargs):
        if directory is None:
            directory = os.getcwd()
        # Compute canonical root once
        self.root = os.path.realpath(directory)
        super().__init__(*args, directory=directory, **kwargs)

    def translate_path(self, path):
        """Translate a /-separated URL to a local file-system path.

        Paths resolving outside of ``self.root`` are rejected with 403.
        """
        # Strip query parameters and fragments
        path = path.split('?', 1)[0]
        path = path.split('#', 1)[0]
        trailing_slash = path.rstrip().endswith('/')

        # Decode URL-encoded path
        try:
            path = urllib.parse.unquote(path, errors='surrogatepass')
        except UnicodeDecodeError:
            path = urllib.parse.unquote(path)

        # Resolve against the canonical root
        path = path.lstrip('/')
        resolved = os.path.realpath(os.path.join(self.root, path))

        # Reject paths outside the root directory
        if resolved != self.root and not resolved.startswith(self.root + os.sep):
            raise PermissionError

        if trailing_slash and not resolved.endswith(os.sep):
            resolved += os.sep
        return resolved

    def send_head(self):
        try:
            return super().send_head()
        except PermissionError:
            self.send_error(403, "Forbidden")
            return None
