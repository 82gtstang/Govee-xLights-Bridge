# Govee xLights Bridge

Control all four Govee H8066 spotlights independently over Wi-Fi from a Windows PC running xLights. Keep the original Govee controller and wiring. No API key or physical pixel port is needed.

**[Download Fast for Windows](https://github.com/82gtstang/Govee-xLights-Bridge/raw/refs/heads/main/Govee-PC-Fast.zip)** · [Printable Fast guide](Fast/Fast-Setup.pdf) · [Fast source](Fast/fast.py)

**Already using the original bridge?** Close it, extract Fast into a separate folder and run **Start-Fast.cmd**. Confirm the H8066 address, press **B** and Enter. Keep your existing xLights controller, channel assignments and sequences. Only run one bridge at a time.

## Choose a speed

| Key | Target updates per second | When to use it |
| --- | ---: | --- |
| **B** | 10 | Start here. Sends individual spotlight commands 15 ms apart. |
| **S** | 5 | Try this if colors skip. Commands are spaced 45 ms apart. |
| **P** | 20 | Experimental. Packs changed spots into one command list. Return to B if colors freeze or only one spot responds. |

These are software limits. Fast has passed simulated network tests. Actual H8066 playback rates and packed-command support still need hardware testing. The original bridge ran on one H8066 installation at a software limit of 2.5 updates per second. Other models are unverified.

## First-time setup

1. Install [Python for Windows](https://www.python.org/downloads/windows/) with the Python launcher. Python 3.11 is a known working choice for the original bridge. No extra packages are needed.
2. Put the PC and spotlights on the same local network. In Govee Home, open the H8066 settings and enable **LAN Control**.
3. Extract the Fast ZIP. Keep **Start-Fast.cmd** beside **fast.py**. Double-click the launcher. If discovery fails or finds multiple sets, enter the intended Govee controller’s private IPv4 address from your router.
4. Select **B** and press Enter. Leave the window open. To switch speeds, stop the bridge with Ctrl+C and relaunch.

## Configure xLights on the same PC

Add one Ethernet controller for Govee. The bridge listens on the PC’s loopback address and sends the translated commands to the spotlights.

| Setting | Value |
| --- | --- |
| Protocol and IP | DDP to `127.0.0.1` on default UDP port 4048 |
| Active / Auto Size | On / Off |
| Channels | 12 for independent colors |
| Layout | Single Line, 1 string, 4 RGB nodes, 1 light per node |
| Assignment | Govee controller, virtual port 1 |

Each spotlight gets three consecutive RGB channels relative to the controller. Spots 1 through 4 use 1–3, 4–6, 7–9 and 10–12 respectively. For one shared color use 3 channels and one RGB node. Fast accepts one complete 3-byte or 12-byte DDP payload per update.

Save, render and enable **Output to Lights**. Run a chase that moves one spot every half-second. Confirm all four positions before increasing the speed. Fast uses xLights for testing. The **T** key belongs to the original launcher only.

## Playback and troubleshooting

The bridge sets brightness to 100% when waking the lights. Initial wake takes about 360 ms. In 12-channel mode, short black gaps send zero RGB and keep the controller awake. Sustained black sends power off after about 550 ms. End with **two seconds of black** before stopping output. The lights may hold their last color if data stops abruptly.

The console reports four-second intervals. The update rate counts outgoing software updates, not device acknowledgments. Static scenes produce fewer updates because the bridge skips unchanged colors.

| Symptom | What to check |
| --- | --- |
| No H8066 discovered | Check LAN Control and Wi-Fi isolation. Try the manual IP prompt. |
| DDP frames stay at zero | Confirm Active, Output to Lights and `127.0.0.1` on the same PC. |
| Rejected packets | Check for exactly 3 or 12 channels on the DDP controller. |
| All lights match | Check for 4 RGB nodes, 12 channels and an effect that varies by node. |
| Colors skip or freeze | Try B or S. If needed, restore the original bridge below. |
| Port in use | Close any duplicate bridge or other listener on UDP 4002 or 4048. |

## Original version and rollback

[Download original ZIP](https://github.com/82gtstang/Govee-xLights-Bridge/raw/refs/heads/main/Govee-H8066-12ch.zip) · [Original guide](GoveeBridge/Setup-Guide.pdf) · [Original source](GoveeBridge/spots.py)

Close Fast. Run **Start-12.cmd** from the original folder. Choose **T** for a four-color test at 40% brightness followed by power off, or **B** for normal playback.

This independent project uses the experimental [Govee LAN segment format](https://github.com/alexluckett/govee2mqtt-segment-control/blob/main/docs/SEGMENT_CONTROL.md). When reporting problems, include the model, firmware, speed mode, xLights version and console counts. Remove personal information and addresses from screenshots.
