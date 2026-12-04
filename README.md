# Catch Up

![Catch Up cover](cover.jpg)

**Tell it what you do. See only what changed for you.**

![Web app builder map](screenshots/role-0.png)

![Security map](screenshots/role-4.png)

Pick a role and a live neon graph builds itself: you in the centre, the tech you work with around you, and this week's real announcements attaching to it. Click any node for the details and the source.

Built at the re:Invent 2026 Attendee Hackathon ("The Scramble"), December 3, 2026.

## What it is and the problem it solves
Big tech events ship hundreds of announcements in a few days. Keynotes overlap, and nobody can keep up. Catch Up takes an event's announcement feed and filters it by your role: web app builder, AI engineer, data engineer, platform / DevOps, security, or founder / CTO. Each card shows whether you can use it today (available, preview, announced) and links to the source.

The demo runs on the real AWS What's New feed from this week: 100 announcements from Nov 29 to Dec 2, 2026.

## How it is built
```
Event feed -> AWS Lambda (collect) -> Amazon Bedrock (map + role scores) -> DynamoDB -> AWS Amplify (page)
```
- `index.html` - the page: event picker, role picker, live relationship graph (canvas, no libraries), ranked cards, architecture flow.
- `items.js` - this week's feed, collected and cleaned.
- `lambda/handler.py` - the collector and Bedrock mapper. For every announcement it asks the model for: what was announced, the problem, the old solution, the new solution, availability, and a 0-10 relevance score plus a "why it matters" line for each role. Results go to DynamoDB so the page never waits on a model.

## Honest status
- Working now: the page, on real data, with keyword-based role matching in the browser.
- Written, not deployed: the Lambda + Bedrock + DynamoDB pipeline. My AWS credentials expired during the hour, so the model-mapped fields (problem / old / new) are not in the demo yet.

## What I learned and what is next
- Scoring every role once at collection time keeps the model out of the page's request path, so the demo cannot stall on a model call.
- Next: deploy the pipeline, add GitHub Universe as a second event, draft posts per platform from the mapped data, and build a graph of how announcements relate to each other to recommend what to learn next.

## Run it
Open `index.html` in a browser.

---

<img src="yuv-logo.png" width="44" alt="YUV.AI">

**YUV.AI** - built by Yuval Avidani

[yuv.ai](https://yuv.ai) | [GitHub](https://github.com/hoodini) | [LinkedIn](https://www.linkedin.com/in/yuval-avidani-87081474/) | [X](https://x.com/yuvalav) | [YouTube](https://youtube.com/@yuv-ai) | [Instagram](https://instagram.com/yuval_770) | [TikTok](https://www.tiktok.com/@yuval.ai) | [Facebook](https://facebook.com/yuval.avidani)
