# Genuine SAFETOK integration review

Review date: 2026-12-10. Target: `saifnakh-sudo/wiqaya-safetok`, branch `feat/genuine-safetok-integration`.

## Source and safe inspection

The actual attachment `Safetok.rar` was retrieved from the referenced chat. Its SHA-256 is `5004de7e60ab6ba7149c0423537cdb5692ec87d468a7fddcade2f327b06e4e4b`. The `/mnt/data` reference did not exist on this Windows host; the attached archive itself was used. Original desktop files and the attachment remain unchanged.

The archive was listed before extraction into an isolated working folder. It contained one directory, two regular HTML files and 11 regular MP4 files. No absolute paths, traversal entries, links or executables appeared in the listing. Original HTML scripts were reviewed as text, never executed. The archive is not committed. Its HTML and media checksums are recorded in `wiqaya-content.json`.

The dark and light pages have identical quiz, tip, video-title, achievement-title and leaderboard-name content. Their colors differ; the integration uses WIQAYA's navy/emerald tokens, Outfit, IBM Plex Mono and Noto Kufi Arabic. The original inline scripts and conflicting styles were replaced with external code that works under WIQAYA's existing script restrictions.

## Feature inventory and corrections

- **Shorts:** all 11 genuine files are preserved locally with original bytes and audio, durations, selection, native controls and completion. No autoplay or simultaneous players. Playback pauses when leaving the Academy. A twelfth “Soon” slot referenced nonexistent `short12.mp4`; it is documented rather than fabricated.
- **Quizzes:** 23 questions in six groups: passwords (4), phishing (3), Wi-Fi (3), Internet safety (5), attack types (5), final check (3). The source declared 30 questions, defined duplicate answer functions and awarded points repeatedly. The integrated denominator is 23, with one award per unique correct question, retries, feedback and local persistence.
- **Advice:** 10 original English cards retained. French/Arabic adaptations qualify oversimplified statements: HTTPS encrypts transport but does not prove trust, a VPN does not prove site legitimacy, and sender addresses may be spoofed. Original English questions and choices are accessible under Original · EN; added explanations provide these qualifications too.
- **Achievements:** the three original badge concepts are now driven by completed quiz questions, phishing questions, videos and existing WIQAYA stories, replacing hard-coded percentages.
- **Ranking:** GhostProtocol, CyberPhantom and NeonSamurai remain explicitly fictional sample profiles. The user's row uses real local quiz completion instead of random animation. There is no actual global leaderboard, account system or network monitoring.
- **WIQAYA:** scanner by synthetic CIN/email, signed risk profile, AI protection plan, defensive phishing practice, recovery checklist, report download, all eight existing bilingual stories, category recommendations, demo fallback, request limits and AI-call cap retained. Native navigation and a SAFETOK-to-scanner action connect the learning and response workflows.
- **Local progress:** only known question/video/story IDs are stored. Invalid data is ignored, unavailable storage falls back to session state, JSON export contains no scanner token or identifier, and reset clears learning progress.

## Media and privacy review

All 11 MP4 files were fully decoded through FFmpeg, including audio/video streams: zero decode errors. Metadata was inspected and 33 frames sampled at 10%, 50% and 90% of each video were visually reviewed. Samples include third-party channel watermarks, animation, live-action footage, product scenes and credits. These observations do not establish ownership. No license/attribution file or transcript accompanied the archive, and the owner confirmed uncertainty about publication rights. Accordingly, all MP4s, archive files and local screenshots remain out of Git history. There was no complete editorial/audio-content or rights clearance review. Existing titles are source labels, not independently verified descriptions of every scene.

Videos can be restored locally using the hash-verified importer. Missing videos leave quizzes and all text-based features working. An allowlisted media endpoint serves only the eleven known MP4 names, rejects other paths and symlinks, supports range requests and uses private caching. It does not expose host paths. Do not publicly deploy the private media until rights are established. No captions were invented; the interface explicitly notes that no source transcripts were supplied.

No personal records were imported from the archive. Scanner tests use only synthetic identifiers, while learning progress contains only lesson/video/question IDs. Fonts and icons are now hosted locally with their notices, removing automatic Google Fonts/CDN requests. Content Security Policy permits local resources and local media only. No analytics, remote video embeds or AI calls were added to the Academy.

## Original media manifest

| File | Original source title | Duration | Bytes | SHA-256 |
| --- | --- | --- | --- | --- |
| short1.mp4 | Password Hacks 101 | 5:48 | 15,007,751 | `3aeb523d9c654783f377e3a13c860bcdce469a7f67c58fffa7cab9b342ece8e4` |
| short2.mp4 | Spot the Scam | 1:13 | 14,978,160 | `5c6e12d49443c57ec7bb10088be316c9d34dbcde3eb46e92c3729ba4df5656d8` |
| short3.mp4 | Secure Your WiFi | 3:09 | 14,224,257 | `627763c6e85c481773a6892df0507bb14c0d25203018299b8dec1509bb4a121b` |
| short4.mp4 | Phishing Attack | 1:32 | 6,031,399 | `55278056b3dc14370a6db284461279f3fabf4eca4838caca3ac2eddcebd00eac` |
| short5.mp4 | Cyber ensurance | 2:41 | 8,244,348 | `1f6564bd4d055f6285e22137d5da56fb917d2a7341e5feae17ea2c999abe2f48` |
| short6.mp4 | The Unseen Enemy | 1:00 | 2,853,896 | `380c879e7b137c65aedccff38dc44434aec1418f7b089391c10e43c9b0fd55cd` |
| short7.mp4 | CyberCrime | 0:55 | 3,579,663 | `d8fd8e81a0a0eb1a1191ce005d235830930fa1084725eedc964c984a22b5a5cb` |
| short8.mp4 | A ransomware story | 1:14 | 2,617,006 | `03ac5f63a3e7ca45d52d523059951b3033d1c36a7502919bcba83d3a55edf689` |
| short9.mp4 | Importance of Cyber Security | 2:29 | 7,661,858 | `4261acdf0165d567aec278c15dd2c965d72fcadf85fda2c95ddfef119f355cd9` |
| short10.mp4 | Cyber Safety | 2:03 | 3,364,929 | `abef869e7eae50fa41303fe074fe0f3628ea9b6e07a54f7b48fb13c164222d5c` |
| short11.mp4 | Being safe on the internet | 2:58 | 9,596,486 | `1d23a8f9c72ac268087a99469136f06db3b629bc397896a9a3557fe277f599bc` |

## Validation scope

Local regression suite: 21 backend tests, three JavaScript syntax checks, existing scanner/recovery browser suite at 1440×900 and 390×844, existing Academy suite at the same sizes, and genuine SAFETOK suite at 1440×1000, 390×844 and 320×740. SAFETOK coverage includes all 23 correct answers, wrong-answer retry, no duplicate scoring, persistence, two unlocked quiz badges, sample ranking, 10 tips, Arabic RTL, original English, keyboard activation, export/reset, all eleven video metadata loads, actual playback/seek/end, unavailable media and corrupted/blocked storage. Browser assertions reject unexpected failed local requests and external asset requests. Screenshots were reviewed visually.

Provider success and failure paths are mocked. All browser servers remove the API key and force the AI allowance to zero. **No paid provider calls were made.** The local dependency audit reported no known vulnerabilities for the resolved requirements (Flask 3.1.3, OpenAI 3.66.0); this is a point-in-time check. Live provider output, physical devices, other browser engines, public deployment and full accessibility certification remain unverified. The request allowance is per process, not a hard currency spending cap.

GitHub CI also exercises the media-absent public checkout, without uploading any of the private videos. Local media, archives, databases, credentials, test artifacts and virtual environments are excluded from commits.


## Wiqaya product naming

On 2026-12-11 the product, interface, module assets and active API routes were renamed to WIQAYA. Original archive names remain here solely to retain accurate provenance and redistribution notices. The original local media folder and browser progress key remain compatible with the previous local setup.
