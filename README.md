# Govee xLights Bridge

Control four Govee H8066 outdoor spotlights independently from xLights over Wi-Fi. Keep the original Govee power supply, controller and cables. No physical pixel port is needed.

**[Download the Windows ZIP](Govee-H8066-12ch.zip?raw=true)** · [One-page setup guide](GoveeBridge/Setup-Guide.pdf) · [Python source](GoveeBridge/spots.py)

## First run

1. Install [Python 3 for Windows](https://www.python.org/downloads/windows/) on the xLights PC. Tested with Python 3.11. No pip packages are required.
2. Connect the PC and spotlights to the same local network. In Govee Home, open the spotlights’ settings and enable **LAN Control**.
3. Extract the ZIP. Keep the launcher and Python file together. Run **Start-12.cmd** and check the discovered H8066 address. If prompted, enter the controller’s local IPv4 address from your router.
4. Press **T** and Enter. Four colors should rotate across the lights at 40% brightness, then switch off. This replaces the current scene.
5. Press **B** and Enter to listen for xLights. Leave the window open during playback.

## xLights setup

Add an Ethernet controller on the same PC. Use the loopback address below for xLights. The bridge handles the separate Wi-Fi connection to the lights.

| Setting | Value |
| --- | --- |
| Protocol and destination | DDP to `127.0.0.1` on the default UDP port 4048 |
| Active / Auto Size | On / Off |
| Channel count | 12 |
| Layout | Single Line, 1 string, 4 RGB nodes, 1 light per node |
| Controller assignment | New Govee controller, virtual port 1 |

Each consecutive RGB triplet drives one spotlight. Channels 1–3, 4–6, 7–9 and 10–12 are relative to this controller. For group color only, use 3 channels and 1 RGB node instead.

Save, render and enable **Output to Lights**. Try a slow chase. The bridge sends up to 2.5 color updates per second and sets brightness to 100% when starting active playback. It expects one 3-byte or 12-byte DDP payload per update.

## Running a show

Start the bridge with **B** before each show. Finish with two seconds of black before stopping output, then press Ctrl+C to exit. If data stops unexpectedly the last color can remain on.

| Symptom | Check |
| --- | --- |
| No H8066 found | Verify LAN Control and the local network. Try the manual IP prompt. |
| DDP packets stay at zero | Check the controller is active, Output to Lights is enabled, and xLights targets 127.0.0.1 on this PC. |
| All spots match during a chase | Check the console reports 12 channels. Verify the model has four nodes. |
| Port in use | Close any duplicate bridge or other listener using UDP 4002 or 4048. |

## Compatibility and feedback

Independent community project tested on one H8066 installation. Other models and firmware are unverified. Segment control uses the experimental [Govee LAN segment format](https://github.com/alexluckett/govee2mqtt-segment-control/blob/main/docs/SEGMENT_CONTROL.md). No Govee API key is required.

When reporting an issue, include the model, firmware, xLights version and packet counts. Remove personal information and network addresses from screenshots.
