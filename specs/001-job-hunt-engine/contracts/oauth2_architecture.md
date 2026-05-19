# Headless OAuth2 Architecture (Google Drive)

To ensure zero interactive browser interruptions during daemon execution:
1. **Initial Setup (One-time manual):** User authenticates via browser to grant `drive.file` scope. The script exchanges the auth code for a `refresh_token`.
2. **Persistence:** The `refresh_token` is stored securely (e.g., local `token.json` or encrypted SQLite).
3. **Daily Execution:** The `google.oauth2.credentials.Credentials` object is built using the `refresh_token` and client secrets.
4. **Auto-refresh:** If the short-lived access token is expired, the `google-auth` library automatically requests a new one using the refresh token, completely bypassing the browser.
