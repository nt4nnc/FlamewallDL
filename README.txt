FLAMEWALL LIST - HOW TO EDIT
============================

All list data lives in the "data" folder:

  data/_list.json      The list order. Each line is a level file name (without .json).
                       The first entry is #1, the next is #2, and so on.
  data/_editors.json   The list editors shown on the right side of the site.
  data/<name>.json     One file per level: name, id, author, verifier, verification
                       (YouTube link), percentToQualify, password, and records.

To change a level, edit its .json file. To add a level, create a new .json file
and add its name to _list.json. To change the order, move names in _list.json.

After editing, rebuild the site by running this in this folder:

  python build.py

That writes a new index.html. Open index.html in a browser to see your changes.

Notes:
- Records are listed as: { "user": "...", "link": "https://...", "percent": 100, "hz": 240 }
- percent 100 counts as a completion; anything lower counts as progress.
- Python 3 is required to run build.py.

SUBMIT RECORD BUTTON
--------------------
The "Submit Record" button opens a form. When someone submits, it opens a
pre-filled GitHub issue in your repo with the record ready to copy into the
level's file. The list staff then review the issue and add the record to
data/<level>.json.

To change where submissions go, edit the SETTINGS block at the top of build.py:
  GITHUB_REPO  = 'your-username/your-repo'   (issues are opened here)
  DISCORD_URL  = 'https://discord.gg/...'     (leave '' to hide the button)

Note: the GitHub issue page asks the submitter to be signed in to GitHub.
Rebuild with build.py after changing these settings.

DISCORD WEBHOOK (where submissions get posted)
----------------------------------------------
1. In Discord, open the server settings for the channel you want submissions in,
   go to Integrations -> Webhooks -> New Webhook, choose the channel, then
   "Copy Webhook URL".
2. Paste that URL into build.py as DISCORD_WEBHOOK = '...' and run: python build.py
3. Keep this URL private. Anyone who has it can post to that channel. If it leaks,
   delete the webhook in Discord and create a new one.

Spam protection built in: a hidden trap field blocks simple bots, and each browser
can submit once per minute. Player names are sent with @mentions disabled.

SUBMIT LEVEL
------------
The "Submit Level" button sends a suggested level to the same Discord channel,
with the level name, creator, verifier, video link, qualifying percent, and notes.

STAFF PING (optional)
---------------------
To ping a staff role on every submission, set STAFF_ROLE_ID in build.py to that
role's ID. Only that role gets pinged; @everyone is never pinged. To get the ID:
Discord Settings -> Advanced -> turn on Developer Mode, then right-click the role
under Server Settings -> Roles and choose Copy Role ID.

GENERATED FILES
---------------
Every submission now produces the exact file you need:
- Record: the full updated data/<level>.json with the new record already added.
  Replace the old file with it. Nothing else needs changing.
- Level: a new data/<new-level>.json, plus an updated data/_list.json with the level
  inserted at the suggested position. Replace _list.json with the new one.
Files are attached to the Discord message, and the submitter can also download them.
Level files have blank "id" and "verifier" if the submitter didn't give them, so check
those before adding the file.

PLAYER FLAGS
------------
To change a player's flag, edit PLAYER_FLAGS in build.py, then run python build.py.
Use the player's name (capitalization doesn't matter) and a country code from
static/images/flags/ (for example 'us', 'de', 'es', 'ua'). Players not listed get the grey "?" flag.

RATED+ PAGE
-----------
There are two lists:
  data/             -> index.html     (the main list, light theme)
  data-ratedplus/   -> ratedplus.html (the Rated+ list, dark theme)

Both use the same format. To add levels to Rated+, put the new level files in
data-ratedplus/ and add their names to data-ratedplus/_list.json in the order
you want. The Rated+ page is built with:  python build.py ratedplus
The main page is built with:              python build.py

Theme colors for Rated+ are in dark_theme.css. Edit that file to change them.
