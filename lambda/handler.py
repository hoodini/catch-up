"""Catch Up - collect an event feed, map each announcement with Amazon Bedrock,
store the result in DynamoDB. Not deployed yet (see README)."""
import html
import json
import os
import re
import urllib.request

import boto3

FEED = os.environ.get("FEED_URL", "https://aws.amazon.com/about-aws/whats-new/recent/feed/")
EVENT = os.environ.get("EVENT_NAME", "AWS re:Invent 2026")
MODEL_ID = os.environ["MODEL_ID"]  # a Bedrock model or inference profile id
TABLE = os.environ.get("TABLE_NAME", "catch-up")
ROLES = ["web", "ai", "data", "platform", "security", "founder"]

bedrock = boto3.client("bedrock-runtime")
table = boto3.resource("dynamodb").Table(TABLE)

PROMPT = """You map one tech announcement into JSON. Use only the text given.
Return JSON with keys: announced, problem, old_solution, new_solution,
availability (one of: available, preview, announced),
roles (object with a 0-10 relevance score for each of: %s),
why (object with one short sentence per role).
Announcement title: %s
Announcement text: %s"""


def clean(raw):
    raw = html.unescape(raw.replace("<![CDATA[", "").replace("]]>", ""))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw)).strip()


def fetch_items():
    req = urllib.request.Request(FEED, headers={"User-Agent": "catch-up"})
    xml = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    for block in re.findall(r"<item>(.*?)</item>", xml, flags=re.S):
        def tag(name):
            m = re.search(r"<%s>(.*?)</%s>" % (name, name), block, flags=re.S)
            return clean(m.group(1)) if m else ""
        yield {"title": tag("title"), "link": tag("link"), "date": tag("pubDate"), "text": tag("description")}


def map_item(item):
    prompt = PROMPT % (", ".join(ROLES), item["title"], item["text"][:4000])
    res = bedrock.converse(
        modelId=MODEL_ID,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 800, "temperature": 0},
    )
    text = res["output"]["message"]["content"][0]["text"]
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


def handler(event, context):
    done, failed = 0, 0
    for item in fetch_items():
        try:
            mapped = map_item(item)
        except Exception as err:  # keep going, report the count
            print("map failed:", item["title"], err)
            failed += 1
            continue
        table.put_item(Item={"event": EVENT, "link": item["link"], **item, "mapped": json.dumps(mapped)})
        done += 1
    return {"mapped": done, "failed": failed}
