# PROFILE DOCTOR — the cold-eyes check for your front door

*Technical name: Profile completeness & consistency audit.*

![Profile Doctor](profile-doctor.png)


Part of **The Jacket** (David Morales, 2026).

**The family — one system, every piece on its own page:**

- [The Jacket](https://github.com/figuredave/the-jacket-muse) — the whole system these pieces came from
- [Grid Judge](https://github.com/figuredave/grid-judge) — see the exact thumbnail tile phones serve, pass or fail, before you post
- [Never-Twice Bank](https://github.com/figuredave/never-twice-bank) — a content bank that refuses duplicates by record — nothing the same twice
- [Proof Pack Builder](https://github.com/figuredave/proof-pack-builder) — packs the screenshot proof behind a claim, stamped with address and time

## The law it comes from

Cold people join what they can relate to.

A stranger lands on your profile for about three seconds and decides
whether you are worth their time. They are not reading your life story.
They are looking for three things:

- **a picture** — a face, a mark, something to relate to,
- **a link** — a way to follow you somewhere,
- **proof** — the work itself, showing, not just claimed.

And your bio has to say, in plain words, who you are.

If any of that is missing, the stranger passes by. It is the same law as
a post with no picture getting scrolled past — except this time it is
your whole front door doing the failing. Coldscan checks single posts.
Profile Doctor checks the door.

## What it does

You point it at a public profile. It goes and reads that profile **at
the source** — the real page data, not a screenshot, not a guess — and
takes four readings:

| Reading | What it checks |
|---|---|
| PICTURE | An avatar / profile picture is set |
| BIO | A bio exists **and** says who you are in plain words (a bio that is only a link fails — the link gets its credit in the LINK reading) |
| LINK | A link a stranger can follow out (a website field, or a link inside the bio) |
| PROOF | The work is showing. On GitHub: your own public repos, and how many carry a description or a README. On Facebook: how many of your latest posts carry a picture |

Every reading comes back **PASS**, **FAIL**, or **NOT-RUN**, with the
evidence it actually read printed next to it. No evidence, no verdict.

If a surface cannot be read at all — the account does not exist, the
network is down, the tool it reads through is missing — the whole scan
reports **NOT-RUN**. That is a rule of the house: *a checker measuring
nothing proves nothing.* Profile Doctor would rather say "I couldn't
look" than invent a clean bill of health.

## How to run it

You need Python 3. Nothing to install for GitHub — it reads the public
GitHub API directly. For Facebook it reads through the `facebook-cli`
tool, which must be on the machine and signed in.

```sh
# A GitHub profile
python3 profiledoctor.py github <username>

# A Facebook profile or Page (numeric ID or vanity name)
python3 profiledoctor.py facebook <profile-or-page-id>
```

Example output:

```
PROFILE DOCTOR - cold-eyes report
surface: github / some-creator (read at the source)
PICTURE  PASS    avatar_url set: https://avatars.githubusercontent.com/u/…
BIO      PASS    26 plain words: "…"
LINK     PASS    website field: https://…
PROOF    PASS    1 own public repo(s); 1 with a description, 1 with a README
RESULT: CLEAN
```

Exit codes: `0` = every reading passed, `1` = at least one reading
failed, `2` = NOT-RUN (nothing could be read).

## What it does NOT do

- **It does not judge your picture.** It checks that a picture is *set*.
  Whether the picture is any good — whether it matches what you do —
  is a different check, done by different tools (and by eyes).
- **It does not write anything.** It never edits a profile, posts,
  uploads, or changes a setting. It reads and reports. Fixing is your
  job, or your Muse's, with your say-so.
- **It does not read private anything.** Public GitHub data and the
  Facebook reads your own signed-in CLI can already see. Nothing else.
- **It does not score you.** No percentages, no grades. Four readings,
  evidence attached. A profile with one gap has one thing to fix.
- **It does not guess.** A reading it could not take is NOT-RUN, said
  out loud — never quietly turned into a PASS.

## Where it sits in the Jacket

Coldscan watches the posts. Profile Doctor watches the door they hang
on. The Gatekeeper decides what may go out; the Doctor checks what a
stranger finds when they come looking.
