"""Release-time constants for the Meta Business app (edit at each release)."""

APP_VERSION = '2026.12.1'
UI_PROTOCOL = 'commentlab-meta-1'

# Graph API version used for every call. None = the BYO app's own default
# version (App Dashboard › Settings › Advanced); the version Meta actually
# served is read back from the ``facebook-api-version`` header and shown in
# Tình trạng.
GRAPH_VERSION = None

# Known end-of-support dates (Graph API changelog, "Available until").
# Fill in at release; unknown versions show "chưa rõ".
GRAPH_SUNSETS = {
    # 'v24.0': '2027-10-08',
}

# Pages a user may open from the app (system browser).
OPEN_URL_HOSTS = ('business.facebook.com', 'developers.facebook.com', 'www.facebook.com')
