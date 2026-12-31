#!/usr/bin/env python3
"""Every sound on the moment the eye sees it. Reads words.json, writes cues.json for repo-of-the-day/scripts/sound.py."""
import json
W = json.load(open("words.json")); at = lambda w, n=1: [q["start"] for q in W if "".join(c for c in q["text"].lower() if c.isalnum()) == w][n - 1]
hit, name, done, ask, bef, runi, one, com, sky, send = at("free"), at("its"), at("done"), at("ask"), at("before"), at("run"), at("one", 2), at("comment"), at("sky"), at("send")
fx = [[0, "whoosh", .4], [.2, "boom", .7], [at("hundred"), "thud", .8], [at("month") - .02, "thud", .9], [at("you") - .2, "whoosh", .6], [at("you") + .1, "pop", .7], [at("uses") - .1, "pop", .6], [at("uses") + .4, "key", .9],
  [at("openai") - .1, "whoosh", .7], [at("it", 2) - .1, "whoosh", .6], [at("it", 2) + .1, "thud", .8], [at("pro") - .15, "tick", .8], [at("pro"), "ding", .5], [hit - .4, "whoosh", .7], [hit, "boom", 1], [hit + .14, "slash", .5], [hit + .2, "pop", .9],
  [name - .1, "whoosh", .5], [name + .1, "pop", .8], [at("opensky"), "sparkle", .5], [at("say") - .1, "whoosh", .5], *[[at("open") - .05 + i * .09, "key", .4] for i in range(8)], [at("downloads") + .25, "pop", .8], [done, "ding", .7],
  [ask - .1, "whoosh", .6], [at("product") - .06, "pop", .7], [at("finds"), "whoosh", .5], [at("reviews") - .06, "pop", .7], [at("tells") + .05, "ding", .5], [at("it", 4) - .1, "whoosh", .7], [at("blue"), "pop", .6], [at("keep") - .1, "whoosh", .5], [at("yours"), "pop", .6],
  *[[at(w) - .06, "warn", .45] for w in ("sends", "buys", "deletes")], [at("asks"), "pop", .7], [at("first") + .1, "key", 1], *[[at(w), "thud", .8] for w in ("windows", "mac", "linux")], [runi - .1, "whoosh", .6], [at("own", 2), "pop", .6],
  [at("or", 2) - .08, "whoosh", .5], [at("chatgpt") + .32, "key", .9], [one - .1, "whoosh", .6], [one + .12, "boom", .6], [at("paid"), "slash", .5], [at("cost"), "thud", .7], [com - .1, "whoosh", .6], *[[sky - .12 + i * .1, "key", .6] for i in range(3)], [sky + .15, "send", .8], [send + .1, "ding", .8], [at("real"), "sparkle", .5]]
json.dump({"duration": 26.7, "bpm": 126, "drums": [[0, at("this", 2) - .05], [hit, one - .05], [com, 26.7]], "stop": [[at("this", 2) - .02, hit - .02], [one, at("paid") - .05]], "music_db": -17, "sfx_db": -11, "clear": True, "sfx": [[round(max(a, 0), 2), b, c] for a, b, c in sorted(fx)]}, open("cues.json", "w"))
