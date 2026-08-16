"""Lightweight update-checker: compares the running app version against a
public remote config and, if newer, points the user at a Google Drive
download link. The app never downloads, stages, or installs the APK
itself — see update_controller.py for why that trade-off was chosen.
"""
