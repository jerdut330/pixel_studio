# Pick reveal · Studio look and motion test

[[ROBLOX GAME/Hoop Legacy/Index|Hoop Legacy]] · [[ROBLOX GAME/Hoop Legacy/Skills/hoop-legacy-game-ui/SKILL|Game UI skill]] · 15 December 2026

**First Studio build.** The owner approved building it in Place1 and uploading Carter and the Seattle and Portland logos to their Roblox account. It has no game logic. [mark-09](file:///D:/Projects/roblox%20studios/Design/mark-09%20-%20Pick%20Reveal%20in%20Studio.jpg)

## What it does

The Seattle crest shrinks into the corner, Carter slides in, his name lands with a ball bounce and a small shake, then the facts and Continue arrive. The sequence takes about three seconds and any press skips it. Continue wipes to a Portland on the clock screen with Watch again.

## Checked

- Played through twice with Continue and Watch again. No console errors.
- All three sounds loaded. Nobody has listened to them yet.
- Layout held at two window shapes, about 1.6:1 and 2.1:1.

## Not checked

- How the motion and sound feel. That is the owner's call.
- Phones, controller and reduced motion. Small text will be tiny on a phone.

## Useful for the next screen

- Everything is in `StarterGui.PickReveal`. Timings are in `BEATS` at the top of the `Reveal` script.
- Design at 1672 by 941 and let one `UIScale` fit the window.
- Roblox text stops at size 100. Put a `UIScale` on the label for bigger names. Edges soften slightly.
- Barlow is available as font asset 12187372847, with a heavy italic.
- Images: Carter 135796933720792, Seattle 84338657097328, Portland 106856662304033. Sounds are from Pro Sound Effects in the Creator Store.
- The owner saved the place as `D:\Projects\roblox studios\Place1.rbxl` on 15 December 2026.
