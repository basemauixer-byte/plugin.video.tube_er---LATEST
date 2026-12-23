# ZMRD|HAUS CONNECT 11.01.24 / Chrome 0.4.0

The existing TubeHaus backend, credentials, Invidious, video playback and cast receiver remain intact.

## Normal Kodi Connect (no extra port)

Install TUBE.ER 11.01.23 and restart Kodi. Chrome 0.4.0 is unchanged. Kodi HTTP JSON-RPC is required as before.
Chrome sends batches of up to ten tracks through Playlist.Add(directory, media=music).
The directory route `connect_queue` creates native music ListItems with title, artist,
duration, artwork and stable ordinal. The extension verifies the resulting queue IDs
and order before starting. New CONNECT queues use signed direct M4A HTTP URLs
on the existing loopback ResourceProxy (or the configured public HTTPS gateway).
This avoids Kodi plugin resolution at each playlist jump and requires no new local
listener. URLs are generated without fetching audio; resolve on GET/HEAD. As with
the public gateway, these expire after 24h or proxy/account restart. Re-transfer
an old queue after update/restart/expiry. M4A must be available; the older plugin
resolver remains available for non-CONNECT fallback, including WebM.
Only thumb/icon/poster art is set; fanart and legacy fanart properties are empty.
The skin or Artist Slideshow may independently supply visualization backgrounds.
The video Cast receiver no longer reads video metadata from an audio player.
This addresses the reported callback error and avoids delayed plugin resolution,
but the Kodi/AF3 native crash has not been reproduced or confirmed fixed.
Artwork is a public YouTube thumbnail; this is not necessarily the album cover.
ID-only playlists use on-demand metadata lookup. Unavailable titles may remain IDs.
The old queue is replaced; transfer is not atomic. Kodi's configured TubeHaus account is used.

## Experimental Yatse Local Device mode (opt-in)

1. Kodi > TUBE.ER settings > TUBEHAUS > YATSE / CONNECT.
2. Enable HTTPS audio gateway. Public HTTPS origin: e.g. https://kodi.example.net
   (no trailing path, no login embedded in URL).
3. Set bind address 127.0.0.1 if reverse proxy is on same host; for a separate
   HAProxy set the Kodi machine's specific private IPv4 address. Default port 18765.
4. Restrict inbound TCP/18765 to the reverse proxy IP only; never forward this
   plaintext listener directly to WAN. Restart Kodi. Configure HAProxy to forward
   the exact path prefix `/tubeer-audio/` to the gateway, without path rewrite.
   Use trusted TLS, access controls/VPN, suppress URL logging for signed links.
5. Kodi must be able to reach the HTTPS origin too, using split DNS if necessary.
6. In Yatse, select Local device, then Add-ons > TUBE.ER > MUSIC · YATSE / CONNECT.
   Browse My playlists, Likes, Recent, Music feed and Charts. Open a track.
   Playlist browsing is paginated at 25 items. Existing Kodi native Music menu unchanged.
   Refresh the listing after expiry or service restart. With gateway enabled, new Chrome
   transfers also use the signed URLs, allowing Yatse to try migrating the active stream.

Gateway is disabled by default; no additional listener in regular Kodi Connect mode.
With enabled gateway, only signed per-track M4A URLs are exposed. URLs expire after 24h
or on service restart/account change, and must be treated as bearer credentials.
Do not share them or retain them in logs. No TubeHaus password/token is sent to Yatse.
The gateway resolves audio only on GET/HEAD and passes Range to the existing proxy.
Max four concurrent active requests; no transcoding and no download storage. Some tracks
may not have M4A available. URL-based playback uses Kodi's own TubeHaus account.

Yatse does not officially guarantee local streaming from add-ons; actual Local Device
playback and playlist migration depend on Yatse's treatment of direct HTTP music items.
These have NOT been tested on real Yatse/Kodi. No changes were made to Yatse itself.
Full bidirectional Chrome-to-Yatse remote control or whole-queue/position migration into
Yatse is not implemented. Prefer WireGuard for remote Kodi control; TLS alone does not
make Kodi JSON-RPC safe to expose publicly. Do not expose port 9090 or EventServer.

11.01.23 tests: Python AST and XML parse, mock Kodi music metadata and Cast guard,
real loopback HTTP GET/HEAD/Range with mock upstream, random queue jumps/revisit,
signature tamper and disabled account rejection. Real Kodi/Yatse and AF3 not tested.
No live server, browser, Kodi, Android or WAN testing.

## 11.01.24 – HTTP / HTTPS / WireGuard

The existing gateway URL is now the primary origin, and a second origin is
optional. Configure one of these modes:

- Kodi-only: disable the gateway. Chrome Connect keeps using the existing
  loopback resource proxy. Yatse on a separate device cannot play loopback links.
- LAN / WireGuard: enable gateway; primary `http://192.168.200.100:18765`,
  bind `192.168.200.100`, port `18765`; leave secondary empty.
- HTTPS: primary `https://kodi.example.net`, bind the Kodi LAN IPv4 if HAProxy
  is remote (or loopback if HAProxy runs on Kodi), port `18765`; secondary empty.
- Both: primary HTTPS and secondary HTTP, or vice versa. Both use a single
  listener and signing key. Yatse Music / Connect now offers separate HTTP and
  HTTPS folders when both origins are set. Chrome-to-Kodi transfers use the
  primary origin. Kodi must be able to reach it (split DNS may be necessary).

HTTP origins must be literal RFC1918 IPv4/loopback, matching bind IPv4 and
listener port. HTTPS can use a separate reverse proxy address and port.
On an invalid configuration the external gateway is not started; Kodi Connect
can still use the loopback proxy. Kodi JSON-RPC is separate (e.g. port 8077);
no additional JSON-RPC port or changes to its credentials are required.
Use one unique gateway port per Kodi instance on a shared IPv4. For simultaneous
access allow TCP gateway port from HAProxy and authorized LAN/WireGuard peers
only. Never expose the plaintext gateway directly on WAN. The signed URLs are
bearer capabilities, regardless of which configured origin is used; avoid logs.
Restart Kodi after updating or changing settings, then recreate the queue.
The existing 24-hour M4A limitation and Yatse compatibility caveats remain.
