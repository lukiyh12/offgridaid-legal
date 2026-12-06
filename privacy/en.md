---
layout: default
title: Privacy Policy
lang: en
permalink: /privacy/en/
---

[한국어](/offgridaid-legal/privacy/)

<!-- Published at https://lukiyh12.github.io/offgridaid-legal/privacy/en/ . Update this file and the published page together when the app changes (network use above all). -->

# Off Grid Aid Privacy Policy

Effective date: November 27, 2026 (Last updated: December 7, 2026)

This policy explains how Off Grid Aid (the "app"), made by LegAI Assistant, Inc. ("we"), handles information.

## 1. Summary

- The app has no sign-up, no login, no ads and no analytics or tracking tools.
- We do not receive or store any personal information through the app. We do not run any server for it.
- What you enter in the app (your ICE card, checklists and so on) and your location are processed only on your device.
- The app uses the internet in one case only: when you explicitly choose to download an optional on-device AI pack (section 5).

## 2. Information stored only on your device

The app stores the following in its private storage on your device when you use the related feature. The app never sends it off your device, and we cannot see it.

| Information | Stored when | Purpose |
| :--- | :--- | :--- |
| ICE (in case of emergency) card: name, nationality, blood type, allergies, medications, emergency contact | You fill in the ICE card | Show it on screen in an emergency |
| Go-bag check marks, household size, pet toggle, and item expiry dates | You tick items or change counts/dates | Keep your checklist, scale quantities, and send expiry reminders |
| Saved feedback drafts (category, text, language, time) | You tap "save" in the feedback sheet | Keep it so you can copy and send it later |
| Display language, large-text, power-saver setting, and selected/detected country code | You change a setting or country | Remember preferences and local emergency numbers |
| Active crisis flow & checked steps (expires after 24 hours) | You tick steps in a crisis flow | Resume where you left off |
| Optional on-device AI model packs (`EmbeddingGemma 2` ~165 MB; `Gemma 4 E2B` ~2.59 GB on 8 GB+ RAM devices) | Only when you tap download | Better on-device search and offline photo/voice/manual grounding |

Your ICE card can contain health information. The app does not add its own encryption; the data sits in the app's private storage, which your operating system protects. Please use a screen lock on your device.

## 3. Location

- With your permission, the app reads your current position from your device's location service (GPS) only when it sorts nearby shelters by distance and direction or shows your coordinates.
- Your location is compared with the shelter list bundled in the app, on your device. It is not stored and never leaves your device.
- The app does not use location in the background.
- If you do not allow location, the guides, emergency numbers and other features still work.

## 4. Device features

- **Notifications:** expiry reminders are local notifications scheduled on your device. No server is involved.
- **Flashlight:** the SOS light switches only the camera LED on and off without capturing images.
- **Optional Photo / Sign Scan (Camera & Photo Picker):** only when you explicitly tap Photo/Sign Scan, your captured or selected photo is downscaled and analyzed strictly offline on-device to match bundled official guides, then deleted immediately from temporary cache/memory. Images are never stored permanently or uploaded.
- **Optional 15-Second Voice / Broadcast Input (Microphone):** only when you explicitly tap the 15-second voice button, up to 15 seconds of audio is processed strictly offline on-device and deleted immediately afterward. Audio is never saved or transmitted off your device.
- **Clipboard:** the app writes to the clipboard only when you tap "copy".

## 5. Internet use: downloading the optional AI packs

- Only when you tap download in the AI Pack sheet, the app fetches public on-device model files over HTTPS from `huggingface.co`, run by Hugging Face, Inc. (United States), and its content delivery network (the 165 MB `EmbeddingGemma 2` search pack, and on 8 GB+ RAM devices the optional 2.59 GB `Gemma 4 E2B` multimodal pack).
- The request contains no information about you: no search text, photos, audio, location, ICE data or device identifiers. Like any internet request, the server can see connection details such as your IP address, the time, the file requested and the app name (User-Agent `OffGridAid`). Hugging Face handles these under its own privacy policy (https://huggingface.co/privacy). We do not receive them.
- Downloaded models run strictly on your device. If you never download a pack, the app does not use the internet at all, and photos or voice inputs never leave your device.

## 6. If you send us feedback

The app never sends feedback by itself. If you copy your feedback and email it to admin@leg-ai.com yourself, we receive your email address and message.

- Purpose: to reply and to fix errors in the app or its data
- Retention: deleted within one year after the matter is closed, unless the law requires us to keep it longer
- Your email provider handles the message under its own policy.

## 7. Operating system backups

If you have turned on device backup (for example Android Auto Backup or iCloud Backup), your operating system may copy your settings, ICE card, checklists and saved drafts from section 2 to your Google or Apple account. That backup is between you and the operating system provider; we cannot access it. The offline shelter database and optional AI model file are excluded from backups. You can change backup settings on your device.

## 8. Sharing, processors and international transfers

We do not receive your personal information, so we do not share it, sell it, give it to processors or transfer it abroad. The download in section 5 is a direct connection from your device to Hugging Face's servers (in the United States and elsewhere).

## 9. Children

The app is not directed at children under 13 (under 14 in South Korea), and we do not receive personal information from anyone, children included, through the app.

## 10. Your choices and how to delete data

Because the information in section 2 is only on your device, you can view, change and delete it yourself:

- ICE card, checklist, feedback drafts: edit or delete them in the app
- AI search pack: delete it in the AI search pack sheet
- Everything: clear the app's data in your device settings, or uninstall the app
- Location, microphone, camera, photo library, and notification permissions: turn them off in your device settings at any time

For emails you sent us (section 6), you can ask us to access, correct or delete them, or to stop using them, at the contact below. Depending on where you live (for example the EU, UK, California or South Korea), you may also have the right to complain to your data protection authority.

## 11. Security

- The app is built so that no personal information reaches us, and we run no server.
- The AI search pack is downloaded over HTTPS only, and the app checks the file's SHA-256 hash before using it.
- Data on your device is protected by your operating system's app sandbox and device encryption. We recommend a screen lock.

## 12. Cookies and similar technologies

The app uses no cookies, advertising identifiers, analytics SDKs or similar tracking technologies.

## 13. Contact

- Privacy contact: LegAI Assistant, Inc. privacy team
- Email: admin@leg-ai.com

## 14. Changes to this policy

We will post any change on this page at least 7 days before it takes effect. If a change means the app would start sending information off your device, we will tell you in the app first and ask for consent where required.

- Previous versions: December 2, 2026 revision (initial AI search pack disclosure)
