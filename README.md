# Chat Fixture

**Reproduce a chat parser bug without attaching somebody's conversation.**

Chat Fixture turns a WhatsApp text export into a content-free JSON fixture for
debugging message order, repeated senders, and multiline handling. Unlike a
viewer, it doesn't reprint any original message, sender, timestamp or filename.
Python only; no network, accounts, dependencies, or alias map on disk.

## Try it on synthetic data

Python 3.10+:

```sh
python3 chat_fixture.py synthetic-chat.txt
python3 -m unittest -v
```

A multiline message from the first sender becomes:

```json
{"seq": 2, "kind": "message", "actor": "person-1", "line_count": 2}
```

The same sender gets the same alias within a file; aliases restart per run.
Useful when a teammate needs to see that person 1 sent two paragraphs before
person 2 replied, not who they are or what was said.

## Use a real export locally

Use an export you are authorized to handle, choose **without media**, and run
`python3 chat_fixture.py /path/to/_chat.txt > fixture.json` locally. Review the
result before sharing. Do not commit or upload the source export.

This is **structural minimization, not guaranteed anonymization**. The sender
pattern, order, record counts, and multiline lengths can still identify a
conversation. It supports common numeric-date Android and bracketed iOS UTF-8
text exports, not ZIPs, localized date words, or all WhatsApp formats. Text that
resembles a timestamp can be misclassified; unsupported lines after a recognized
header count as continuations. To reproduce an encoding or exact timestamp
bug, handcraft a synthetic example instead. Independent project, not affiliated
with WhatsApp or Meta.

## Why not a viewer?

[WhatsLens](https://github.com/Alokakki/WhatsLens) is an offline viewer and
PDF exporter. [WhatsR](https://gesiscss.github.io/WhatsR/) parses, anonymizes and
visualizes chats for analysis in R. Chat Fixture is deliberately smaller:
a share-reviewable JSON structure for parser tests, with no content passthrough
mode. MIT.
