# NetGuard IDS

A real-time network intrusion detection system with a cloud-hosted dashboard,
built during my cybersecurity internship.

## Project Goal

Monitor devices on a network (laptops, phones, cameras, smart-home devices)
and detect suspicious behaviour — port scans, unusual outbound connections,
data exfiltration patterns — using a custom rules engine. Alerts appear in
real time on a web dashboard that can be hosted in the cloud.

## Phase 1 — Foundation (Week 1)

Goal: build the core engine before touching the dashboard.

| Day | Task | Status |
|-----|------|--------|
| Monday | Project setup, virtual environment, folder structure, Git | Done |
| Tuesday | Packet capture module (Scapy) | Done |
| Wednesday | Device fingerprinting (MAC/OUI lookup) | Done |
| Thursday | SQLite database schema | Done |
| Friday | Connect capture -> database pipeline | Done |

## Setup Instructions (VS Code)

1. Open the project folder in VS Code
   ```
   code netguard-ids
   ```

2. Create a virtual environment
   ```
   python3 -m venv venv
   ```

3. Activate it
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. Install dependencies
   ```
   pip install -r requirements.txt
   ```

5. Run the starter app
   ```
   python main.py
   ```

   You should see a startup banner confirming the project structure is correct.

## Project Structure

```
netguard-ids/
├── main.py            # Entry point
├── config.py          # Central configuration
├── requirements.txt   # Python dependencies
├── capture/           # Packet capture & sniffing logic (Day 2+)
├── db/                # Database models & queries (Day 4+)
├── utils/             # Helper functions (device fingerprinting, etc.)
├── data/              # SQLite database files (not committed to Git)
└── logs/              # Application logs (not committed to Git)
```

## Day 1 Learning Notes

**What I did today:**
- Set up a Python virtual environment to isolate project dependencies
  from my system Python -- this avoids version conflicts between projects.
- Created a clean folder structure separating concerns: capture logic,
  database logic, and utilities each get their own folder.
- Wrote `config.py` as a single source of truth for settings, so later
  modules import from here instead of hardcoding values.
- Initialized Git so every day's progress is tracked in version history.

**What I can explain to my supervisor:**
- Why virtual environments matter (dependency isolation, reproducibility)
- Why I separated the project into folders by responsibility
  (this is the start of good software architecture -- separation of concerns)
- What `config.py` does and why centralizing settings is good practice

**Tomorrow (Tuesday):** Build the packet capture module using Scapy --
capture live traffic and print source IP, destination IP, and protocol
for each packet.

## Day 2 Learning Notes

**Important — running this requires admin/root privileges:**
- Windows: open your terminal/VS Code "as Administrator" AND install
  [Npcap](https://npcap.com) first (Scapy needs it to read raw packets
  on Windows). Without Npcap, sniffing silently fails or errors out.
- macOS/Linux: run with `sudo python3 main.py`

**How to run today's capture module:**
```
python main.py
```
You should see a banner, then a live stream of packets as your
computer sends and receives traffic. Open a browser tab or ping
a website in another terminal to generate traffic and watch it
appear. Press `Ctrl+C` to stop.

**What I did today:**
- Built `capture/sniffer.py` using Scapy's `sniff()` function, which
  calls our `handle_packet()` function once for every packet seen
  on the network interface.
- Learned to distinguish protocols (TCP vs UDP) by checking which
  "layer" is present on the packet object.
- Connected the sniffer into `main.py` so the whole pipeline runs
  with one command.

**What I can explain to my supervisor:**
- Why packet sniffing needs elevated (admin/root) privileges —
  reading raw network traffic is a sensitive OS-level operation.
- The difference between TCP and UDP at a packet level, and why
  an IDS needs to inspect both.
- What a "callback function" is and why Scapy's design uses one
  (`prn=handle_packet`) instead of returning all packets at once.

**Tomorrow (Wednesday):** Device fingerprinting — identify what
*kind* of device sent each packet using its MAC address.

## Day 3 Learning Notes

**How to test today's module:**
```
python utils/fingerprint.py
```
This runs a few sample MAC addresses through the fingerprinting
logic and prints what vendor/device type each one resolves to.
No admin privileges needed for this one — we're just doing a
table lookup, not touching the network.

**What I did today:**
- Built `utils/fingerprint.py`, which takes a MAC address and looks
  up its OUI (the first 3 bytes) against a small hand-built table to
  guess the manufacturer and likely device type (phone, laptop,
  camera, etc).
- Wrote `normalize_mac()` to handle the fact that MAC addresses show
  up in different formats depending on the OS/tool — sometimes with
  colons, sometimes dashes, sometimes no separator at all.
- Made unknown OUIs fail gracefully (return "Unknown" instead of
  crashing) since a real network will constantly show us devices we
  don't have in our table.
- Mapped device types to emoji icons for later use on the dashboard.

**What I can explain to my supervisor:**
- What a MAC address OUI is and why it reveals the manufacturer
  (it's literally registered to companies by the IEEE)
- Why this matters for security: an IDS that can say "this is your
  iPhone" vs "this is an IP camera" can apply very different rules
  to each — a phone making lots of outbound connections is normal,
  a camera doing the same at 3am is suspicious
- Why I designed this to fail gracefully on unknown devices instead
  of crashing — defensive programming, since production systems
  can't break just because they see something new

**Tomorrow (Thursday):** Design the SQLite database schema — tables
for devices, alerts, and traffic logs, so the data our sniffer and
fingerprinter produce actually gets stored somewhere.

## Day 4 Learning Notes

**Important — this lives in `db/` and `config.py` is one level up,
so it must be run as a module, not a plain script:**
```
python -m db.database
```
Running `python db/database.py` directly will fail with
`ModuleNotFoundError: No module named 'config'` — this is a classic
Python "relative import" gotcha. The `-m` flag tells Python to treat
`db` as a package and run `database.py` from inside it, which keeps
the import paths consistent with how the rest of the app will import
this module later (e.g. `from db.database import insert_alert`).

**What I did today:**
- Designed three tables: `devices` (one row per physical device),
  `alerts` (one row per suspicious event), and `traffic_logs` (one
  row per packet observed). Kept them separate because they grow at
  very different rates and represent different kinds of data.
- Used an "upsert" pattern for devices — INSERT the first time we see
  a MAC address, UPDATE its last_seen timestamp every time after that,
  so the table never fills up with duplicate rows for the same device.
- Linked `alerts` to `devices` using a foreign key (`device_id`), so
  we can ask "show me every alert for this specific device" later,
  the same way the dashboard's device detail view needs to.
- Wrote `count_distinct_ports()` — a function that counts how many
  different destination ports one source IP has hit recently. This is
  the exact building block Phase 2's port-scan detection rule will
  use; today's database design directly sets up tomorrow's logic.
- Stored timestamps as ISO-format text since SQLite has no native
  date type — this keeps them sortable and human-readable at once.

**What I can explain to my supervisor:**
- Why I split the data into three tables instead of one — different
  growth rates and different kinds of records (device identity vs.
  events vs. raw packets) make separate tables faster to query and
  easier to reason about.
- What "upsert" means and why it matters: without it, a busy device
  sending thousands of packets would create thousands of duplicate
  rows instead of one row that just updates its last_seen time.
- Why I built `count_distinct_ports()` today even though nothing
  calls it yet — designing the database with tomorrow's detection
  logic in mind avoids having to redesign the schema later.
- The real-world investigation from yesterday (tracing 109.61.38.38
  to Windows Delivery Optimization) is exactly the kind of manual work
  this database will eventually automate — once Phase 2's rules engine
  is built, that whole investigation happens instantly instead of by
  hand with netstat and tasklist.

**Tomorrow (Friday):** Connect the Day 2 sniffer and Day 3 fingerprinter
directly into this database, so every packet captured and every device
identified gets saved automatically — completing the Phase 1 pipeline.

## Day 5 Learning Notes — Phase 1 Complete

**How to run the full pipeline:**
```
python main.py
```
(Windows: run the terminal as Administrator. macOS/Linux: use
`sudo python3 main.py`.) The terminal will show the same live packet
printout as Day 2, plus new `[DEVICE]` lines whenever a new device is
identified via ARP. Behind the scenes, every line is now also being
written into `data/netguard.db`.

**To check what's been saved after running it for a while**, open a
second terminal (with the venv activated) and run:
```
python -c "from db.database import get_all_devices; print(get_all_devices())"
```

**What I did today:**
- Rewrote `capture/sniffer.py` so every captured IP packet is saved via
  `insert_traffic_log()` instead of only being printed to the terminal.
- Added `handle_arp()` — a new function that listens specifically for
  ARP packets, since ARP is the best source of MAC addresses on a local
  network. Every ARP packet now gets fingerprinted (Day 3's logic) and
  saved to the devices table (Day 4's schema) via `upsert_device()`.
- Updated `main.py` to call `initialize_database()` before capture
  starts, so the database and its tables are guaranteed to exist even
  on a brand new machine running this for the first time.
- Verified the full pipeline end-to-end with a simulation: fingerprint
  a MAC address, save it as a device, log two packets, then read
  everything back out of the database successfully.

**What I can explain to my supervisor:**
- Why ARP packets needed a separate handler — they don't carry an IP
  layer the same way TCP/UDP packets do, so Day 2's original code
  silently skipped every single one. ARP is also exactly where MAC
  addresses come from, which made it the natural place to plug in
  Day 3's fingerprinting.
- The full pipeline in one sentence: a packet is captured by Scapy,
  routed to either device-handling or traffic-logging depending on its
  type, and permanently written to SQLite — turning four days of
  separate building blocks into one working system.
- Why `initialize_database()` is called every time the app starts
  rather than as a manual one-time setup step: it's idempotent (safe
  to run repeatedly), which removes an entire category of "did you
  remember to set up the database" bugs.

**Phase 1 is now complete.** The system can observe a real network,
identify what's on it, and remember everything permanently. Phase 2
will build the rules engine on top of this — reading from traffic_logs
and devices to automatically detect port scans, brute-force attempts,
and suspicious outbound connections, instead of the manual netstat/
tasklist investigation done by hand earlier this week.
