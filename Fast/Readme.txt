H8066 FAST BRIDGE | Windows test version
Stop the old bridge. Extract both files with this guide to a new folder.
Run Start-Fast.cmd, verify the H8066 address and type B then Enter.
If discovery fails enter the H8066 controller's LAN address at the prompt.
Leave xLights on 127.0.0.1, DDP, 12 channels, 4 RGB nodes. No Falcon edits.
Try a chase with one new light every half-second, then try faster transitions.

B   Fast. Up to 10 color frames/s. Individual commands spaced 15 ms.
S   Slower. Up to 5 color frames/s. 45 ms spacing if the lights skip.
P   Experimental. Up to 20 frames/s using a command list in one packet.
    Only use if all four lights respond correctly. Return to B if one
    light changes, colors freeze, or you see incorrect colors.
Close and relaunch to switch modes. Ctrl+C stops the program.
The console shows transmitted color updates averaged over four seconds.
Static scenes send fewer commands by design. No device feedback is implied.

The first wake still allows ~360 ms for power and brightness commands.
On 12 channels a short black gap sends zero RGB and keeps the unit awake.
After about 550 ms of sustained black, the bridge sends power off.
End with two seconds of black before stopping output. Last colors may hold
if output stops unexpectedly. Use the Govee app to turn off if necessary.
To restore the previous setup close this version and run Start-12.cmd.
