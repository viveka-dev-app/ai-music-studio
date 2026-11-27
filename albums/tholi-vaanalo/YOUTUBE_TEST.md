# KathaRaaga YouTube upload test

This album selects one existing video as a smoke test. Its YouTube title and description are marked **TEST**. The thumbnail is a copy of `nee-navve-na-lokam/images/15.png`. No caption file is attached because the lyric draft has no verified timing.

Preview the upload plan with a future date:

```powershell
python -m ai_music_studio youtube albums/tholi-vaanalo/album.yaml `
  --start-date 2027-01-15 --dry-run
```

Before a live test, inspect the OAuth-bound channel:

```powershell
python -m ai_music_studio youtube-channel --expected "@KathaRaaga" `
  --client-secrets client_secret.json --token-file .youtube-token-katharaaga.json `
  --reauthorize
```

The live upload uses the `youtube.channel: '@KathaRaaga'` guard in `album.yaml`; pass the same `--token-file` used in the channel check. The previous KathaRaaga test video was deleted, but its local record remains in `youtube_uploads.json`. A previous test on a different channel is preserved as `youtube_uploads.wrong-channel.json`.

The test album requests a private `[TEST] Tholi Vaanalo | KathaRaaga` playlist, which was created
on the last run. Rerunning with the saved start date checks whether the recorded video still exists;
if it was deleted, the uploader archives its old record, uploads it again, and adds the new video
to the existing playlist.

```powershell
.\.venv\Scripts\python.exe -m ai_music_studio youtube albums/tholi-vaanalo/album.yaml `
  --start-date 2027-01-15 --token-file .\.youtube-token-katharaaga.json
```
