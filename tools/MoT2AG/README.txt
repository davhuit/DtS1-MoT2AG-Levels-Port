MoT2AG 2.1
Brings Death to Spies: Moment of Truth models into Alekhine's Gun
=================================================================

WHY
The Alekhine's Gun level editor opens Moment of Truth models (.SMF version 202), but the game itself only
loads version 203. That is why they show up in the editor and not in the game. The two versions are almost
identical: this tool converts them. It also reads version 201.

HOW TO USE
1. Start MoT2AG.exe.
2. Choose what to convert: a folder or .SMF files from your Moment of Truth folder. Keep them where they are in
   the game folder: MoT2AG uses their location to find the textures.
3. Choose where to put the result: your Alekhine's Gun folder (found automatically if it is a Steam install).
4. Click Convert, then restart the level editor. The models are in the Brushes list.

Your Moment of Truth files are never modified. In Alekhine's Gun, files that already exist are kept, unless you
tick "Replace files". If something goes wrong, look at MoT2AG.log, next to MoT2AG.exe.

Original Death to Spies: its models are the same version, but packed in .vfs archives, so they can't be picked
directly. Use the ones from Liz Shaw's Moment of Truth Addon.

NORMAL MAPS
The two games store normal maps (_bump.bmp and so on) differently. MoT2AG 2.1 converts them; without it, one half
of every wall near a light is burnt white and the other half stays dark. If you used an older version, convert
again with "Replace files" ticked.

COLLISION
Some models (mostly cutscene props) have no collision: the player walks through them. MoT2AG can add a simple solid
box. Good for furniture, not for rooms, buildings or skies: the player would be stuck inside.

IN THE EDITOR
- Double-click a model in the Brushes list to place it. If you can't see it, turn on Modify > Snap to Objects:
  by default, objects stick to the terrain, below the floors.
- "Export to Game" stays grey until you set Mission > Mission Name.
- The player starts at a TagPoints > Player Spawn.
- To start a custom level: add -console to the Steam launch options, open the console in the main menu, and type
  Game.LoadLevel "YourMissionName". The level also needs Levels\YourMissionName\YourMissionName.lua
  (the developers left an example: Scripts\Levels\Template.lua).

WHAT WAS TESTED
- All 3874 models of a Moment of Truth install (with the Addon and MoTmod) convert without an error,
  and so do the 2403 models of the original Death to Spies.
- In game: one room of about 30 objects, from the Rolik_Kabinet cutscene, plus a billiard table.
- Not tested in game yet: characters, animated models, weapons, version 201 models.

Made by Hiei- and Claude.
