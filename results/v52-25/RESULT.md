# Cloud Result: v52-25

- status: **failed**
- finished: 2026-12-30T03:31:23+00:00
- duration: 0.07s
- files: 1

## Files
- `job.py` (11041 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-11/cloud-open-11/results/v52-25/job.py", line 199, in <module>
    SPEC = {"domain": "media_musicbrainz", "category": "text", "base": "https://musicbrainz.org/ws/2/release/?query={q}&fmt=json&limit=100&offset={off}", "kind": "json_path", "path": "releases", "regex": {"id": "id", "title": "title", "summary": "status", "url": "id"}, "fields": {}, "queries": ["artificial intelligence", "machine learning", "open source", "climate change", "quantum computing", "biotechnology"], "pages": 2, "cloud": true, "bot": true, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                                                                                                                                                                                                                                                    ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```