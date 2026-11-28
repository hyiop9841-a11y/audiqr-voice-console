# AudiQR Local Voice Console

A GitHub Pages dashboard plus an optional Windows local bridge for testing reachability of Yarsa Tech AudiQR / eSpeaker devices on your own Wi-Fi.

## What this project does

- Hosts a static dashboard on GitHub Pages.
- Uses your browser's installed speech voices for a local Nepali voice preview.
- Lets you enter a private LAN IP and test a small, explicit list of TCP ports.
- Includes an optional generic HTTP POST sender for an endpoint and payload format that you have independently confirmed is supported by your exact device/service.
- The Windows bridge uses only Python's standard library and listens on `127.0.0.1` only.

## Important compatibility limitation

Yarsa's published AudiQR product pages describe multiple models and setup/network differences. This project does **not** claim that all models expose the same local playback API. A successful IP/port probe means only that a TCP port answered; it does not prove the device accepts custom announcements.

No undocumented endpoint, MQTT topic, password, SMS command, or payment-control command is guessed or sent. Do not use this project to modify payment settings. For actual custom playback, obtain the supported API/protocol and authentication requirements from Yarsa/eSewa support, then configure the exact endpoint and content type in the dashboard.

## Publish on GitHub Pages

1. Download and unzip `audiqr-github-project.zip`.
2. Sign in to GitHub and create a new **Public** repository, for example `audiqr-voice-console`.
3. Choose **Add file → Upload files**.
4. Upload `index.html`, `bridge.py`, `start-bridge.bat`, `README.md`, and `.gitignore` from the unzipped folder. Commit the changes.
5. In the repository, open **Settings → Pages**.
6. Under **Build and deployment**, choose **Deploy from a branch**.
7. Select branch **main**, folder **/(root)**, then click **Save**.
8. Wait for GitHub Pages to publish. Open the Pages URL shown in Settings → Pages.

## Run the Windows bridge

The dashboard hosted on GitHub Pages cannot freely scan your private Wi-Fi. The local bridge provides a small, explicit LAN probe and HTTP forwarder.

1. Install Python 3 for Windows from https://www.python.org/downloads/ if it is not already installed. During setup, select **Add Python to PATH**.
2. Double-click `start-bridge.bat` in the unzipped project folder.
3. Leave the black terminal window open.
4. Open your GitHub Pages website in Chrome or Edge.
5. Click **Check bridge**. It should say the local bridge is running.
6. Enter your eSpeaker's local IP address (the address assigned by your router), then click **Check device**.

The bridge checks only the selected ports: 80, 443, 8080, 8000, 5000, 1883, and 8883 by default. It does not discover devices automatically.

## Sending a custom message/audio

The **Send test request** control is intentionally manual. Use it only after Yarsa/eSewa provides the correct local HTTP endpoint, request method, expected content type, and payload format for your model. The bridge forwards the exact bytes you select; it does not translate speech or infer a proprietary protocol.

The browser's speech preview is played on your laptop. The Web Speech API does not provide a portable audio file to this page, so use an audio file you already have if the documented device endpoint accepts an audio upload.

## Privacy and network safety

- The bridge binds to `127.0.0.1`, not your whole Wi-Fi network.
- It accepts only private LAN IP addresses and a small allowlist of ports.
- It does not store IP addresses, text, audio, or credentials.
- Do not share device serial numbers, Wi-Fi passwords, API keys, or payment credentials in a public GitHub repository.
- Do not expose the bridge port to the public internet.

## Official references

- Yarsa Tech eSpeaker overview: https://yarsa.tech/customers
- AudiQR G1WP: https://www.yarsa.tech/products/audiqr_g1wp
- AudiQR W1P: https://www.yarsa.tech/products/audiqr_w1p
