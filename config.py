"""
config.py — Central configuration for NetGuard IDS

Phase 1 / Day 1 (Monday)
-------------------------
This file holds settings that other modules will import.
Keeping configuration in one place means we don't repeat
ourselves (DRY principle) and makes it easy to change
behaviour later without hunting through every file.
"""

import os

# --- Project paths ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# --- Database ---
DB_PATH = os.path.join(DATA_DIR, "netguard.db")

# --- Capture settings ---
# Network interface to sniff on.
# Linux: usually "eth0" or "wlan0"
# Windows: use the friendly name shown by `ipconfig` or Npcap, e.g. "Wi-Fi"
# macOS: usually "en0"
#
# Leave as None to let Scapy pick the default interface automatically.
NETWORK_INTERFACE = None

# How many packets to capture before stopping (0 = unlimited, runs forever)
PACKET_COUNT = 0

# --- General ---
APP_NAME = "NetGuard IDS"
VERSION = "0.1.0-phase1"
