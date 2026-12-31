# Submission checklist

Use this checklist for the Scenario 13 first-round submission. Keep team identifiers in the private proposal copy and in the email draft only.

## Required by the Participant Handbook

- [x] Project proposal is a PowerPoint file in English.
- [x] Proposal includes project overview, team responsibilities, pain points, user journey, technical architecture, workflow, expected outcomes and implementation path.
- [x] Demo video has one final shareable URL that opens while logged out.
- [ ] The submission is sent to `aiagent_contest@cyberport.hk`.
- [x] The email draft uses `[Application Number] - AI Agent Challenge Proposal Submission`.
- [ ] The team confirms the exact closing time for 03 January 2027 with the organiser.

## Private package preflight

- [x] Private proposal contains the registered team details and participant reference.
- [x] Private proposal was rebuilt from the current public deck builder.
- [x] PowerPoint COM opened the private proposal in read-only mode and reported 14 slides in 16:9 layout.
- [x] Private ZIP passes integrity testing.
- [x] Private ZIP excludes `team.json` and other registration-only files.
- [x] Public Git history contains no registration identifier or API key.

## Demo and link preflight

- [x] GitHub video landing page returns HTTP 200 without authentication.
- [x] jsDelivr CDN returns HTTP 200 with `video/mp4` for the validated commit.
- [x] Pinned raw MP4 returns HTTP 200 and matches the local 3:23 recording.
- [x] English captions return HTTP 200 and match the public video.
- [x] Fresh signed-out Edge sessions played the fast-start MP4 at seven positions each at 1440×900 and 390×844.
- [x] Slide 14 in both PowerPoint decks links to the same pinned video.
- [x] The private ZIP excludes the older extended video and its captions.
- [ ] Confirm the final video URL on a physical mobile device.
- [x] Use the jsDelivr URL as the primary email link. Keep GitHub and raw URLs as fallbacks.

## What to say during review

- [x] Launch the dedicated offline session and check **Visual Agent Workflow** during generation.
- [x] Run **Challenge the AI**, explain the deliberate injection and show that the repaired test remains blocked. Start a clean Mathematics or Physics demo for export.
- [x] Show a wrong answer being rejected, the verified answer being accepted and the curriculum source being opened.
- [x] Approve every content item and slide before downloading the `DEMO COPY` `READY` PowerPoint.
- [x] Request a change and show that the next download is locked until re-approval.
- [x] State that approvals in the recording are synthetic.
- [x] State that teacher-pilot timing has not been measured.
- [x] Describe the benchmark denominator and unavailable paired runs accurately.

## Send and archive

- [ ] Attach the private proposal, not the public generic deck.
- [x] The email draft contains the same jsDelivr URL used in the preflight test.
- [ ] Include the repository and benchmark links only if the organiser accepts supporting materials.
- [ ] Save the sent email and the organiser's receipt or acknowledgement.
- [ ] Keep the private proposal, ZIP, team metadata and email archive outside GitHub.

## Current public links

- [GitHub video landing page](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4)
- [jsDelivr streaming MP4](https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4)
- [Pinned raw MP4](https://raw.githubusercontent.com/Platypus27-coder/verilesson-mcp/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4)
- [English captions](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.en.srt)
