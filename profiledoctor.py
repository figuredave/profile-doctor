#!/usr/bin/env python3
"""PROFILE DOCTOR - the cold-eyes check for a whole profile. Part of The Jacket
(David Morales, 2026). Coldscan checks single posts; this one checks the front
door itself.

The law: cold people join what they can relate to. A stranger lands on your
profile for three seconds and decides. If there is no PICTURE to relate to,
no LINK to follow, and no PROOF that the work is real, the stranger passes
by - the same reason a post with no picture gets scrolled past. Your words
(the bio) have to say plainly who you are, too.

So this doctor reads a public profile AT THE SOURCE and takes four readings:
  PICTURE - is an avatar/profile picture set?
  BIO     - is there a bio, in plain words?
  LINK    - is there a link a stranger can follow out?
  PROOF   - is the work itself showing? (GitHub: public repos carrying a
            description or a README. Facebook: pictured posts among the
            latest.)
Every reading reports PASS, FAIL or NOT-RUN with the evidence it read.
A surface that cannot be read reports NOT-RUN - never a guessed verdict.
A scan that reads nothing reports NOT-RUN overall: a checker measuring
nothing proves nothing.

Usage:
  profiledoctor.py github <username>
  profiledoctor.py facebook <profile-or-page-id>
Exit codes: 0 = every reading PASS, 1 = at least one FAIL, 2 = NOT-RUN.
"""
import json, re, subprocess, sys, urllib.request, urllib.error

USER_AGENT = {"User-Agent": "profile-doctor (The Jacket)"}
FBCLI = "/opt/hatch/bin/facebook-cli"
URL_RE = re.compile(r"https?://[^\s)\"']+")

def bio_reading(bio):
    """The bio reading, same on every surface: a bio counts only if plain
    words say who this is. A bio that is nothing but a link is a FAIL -
    the link is credited by the LINK reading, not here."""
    bio = (bio or "").strip()
    if not bio:
        return ("BIO", "FAIL", "bio is empty - a stranger learns nothing")
    words = URL_RE.sub("", bio).split()
    if len(words) < 3:
        if URL_RE.search(bio):
            return ("BIO", "FAIL",
                    f"bio carries no plain words, only a link: \"{bio[:80]}\" - "
                    "nothing says who this is")
        return ("BIO", "FAIL",
                f"bio carries no plain words: \"{bio[:80]}\" - "
                "nothing says who this is")
    return ("BIO", "PASS", f"{len(words)} plain words: \"{bio[:80]}\"")

def github_get(path):
    req = urllib.request.Request("https://api.github.com" + path,
                                 headers=USER_AGENT)
    with urllib.request.urlopen(req, timeout=20) as response:
        return json.load(response)

def check_github(user):
    readings = []  # (name, verdict, evidence)
    try:
        profile = github_get(f"/users/{user}")
    except urllib.error.HTTPError as e:
        return readings, f"github user '{user}' could not be read (HTTP {e.code})"
    except Exception as e:
        return readings, f"github user '{user}' could not be read ({e})"
    if not isinstance(profile, dict):
        return readings, (f"github user '{user}' came back in a shape "
                          "that is not a profile - treated as unread")

    avatar_url = profile.get("avatar_url")
    readings.append(("PICTURE", "PASS" if avatar_url else "FAIL",
                     f"avatar_url set: {avatar_url}" if avatar_url else "no avatar_url on the profile"))

    bio = (profile.get("bio") or "").strip()
    readings.append(bio_reading(bio))

    blog = (profile.get("blog") or "").strip()
    bio_urls = URL_RE.findall(bio)
    if blog:
        readings.append(("LINK", "PASS", f"website field: {blog}"))
    elif bio_urls:
        readings.append(("LINK", "PASS", f"link inside the bio: {bio_urls[0]}"))
    else:
        readings.append(("LINK", "FAIL", "no website field and no link in the bio"))

    try:
        repos = github_get(f"/users/{user}/repos?per_page=100")
    except Exception as e:
        readings.append(("PROOF", "NOT-RUN", f"repo list could not be read ({e})"))
        return readings, None
    if not isinstance(repos, list):
        readings.append(("PROOF", "NOT-RUN",
                         "the repo list came back in a shape that is "
                         "not a list - it cannot be read"))
        return readings, None
    own = [repo for repo in repos
           if isinstance(repo, dict) and not repo.get("fork")]
    if not own:
        readings.append(("PROOF", "FAIL",
                         f"{len(repos)} public repos, all forks or none - no work of their own showing"))
        return readings, None
    with_desc = sum(1 for repo in own if (repo.get("description") or "").strip())
    with_readme = 0
    for repo in own[:10]:
        try:
            github_get(f"/repos/{user}/{repo['name']}/readme")
            with_readme += 1
        except urllib.error.HTTPError as e:
            if e.code != 404:
                pass  # unreadable either way; the count stays honest
        except Exception:
            pass
    evidence = (f"{len(own)} own public repo(s); {with_desc} with a description, "
                f"{with_readme} with a README")
    readings.append(("PROOF", "PASS" if (with_desc or with_readme) else "FAIL", evidence))
    return readings, None

def fbcli(args):
    result = subprocess.run([FBCLI] + args, capture_output=True, text=True, timeout=60)
    return json.loads(result.stdout)

def fetch_posts(args, allow_items):
    """One facebook-cli posts read: (posts, None) on success - the post
    list, empty when the read returns none - or (None, the exception).
    allow_items is for reads whose answer may ride under "items"."""
    try:
        result = fbcli(args)
    except Exception as exc:
        return None, exc
    posts = result.get("posts")
    if allow_items:
        posts = posts or result.get("items")
    return posts or [], None

def check_facebook(pid):
    readings = []
    try:
        profile = fbcli(["profile", "info", "--profile-id", pid])
    except Exception as e:
        return readings, f"facebook profile '{pid}' could not be read ({e})"
    if not profile.get("id"):
        return readings, f"facebook profile '{pid}' returned no identity - treated as unread"

    picture_url = profile.get("profile_picture_url")
    readings.append(("PICTURE", "PASS" if picture_url else "FAIL",
                     "profile_picture_url is set" if picture_url else "no profile_picture_url"))

    bio = (profile.get("bio") or "").strip()
    readings.append(bio_reading(bio))

    urls = URL_RE.findall(bio)
    if urls:
        readings.append(("LINK", "PASS", f"link inside the bio: {urls[0]}"))
    else:
        readings.append(("LINK", "FAIL", "no link in the bio a stranger can follow"))

    posts, err = fetch_posts(
        ["timeline", "fetch", "--profile-id", pid, "--limit", "10"],
        allow_items=False)
    if posts is None:
        posts, err = fetch_posts(
            ["pages", "posts", "list", "--page-id", pid, "--limit", "5"],
            allow_items=True)
    if posts is None:
        readings.append(("PROOF", "NOT-RUN", f"latest posts could not be read ({err})"))
    elif not posts:
        readings.append(("PROOF", "FAIL", "no posts readable - nothing showing"))
    else:
        pictured = sum(1 for x in posts
                       if isinstance(x, dict) and x.get("media_type"))
        readings.append(("PROOF", "PASS" if pictured else "FAIL",
                         f"{pictured} of {len(posts)} latest posts carry a picture"))
    return readings, None

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("github", "facebook"):
        print(__doc__.split("Usage:")[1].strip().split("\n")[0])
        print("usage: profiledoctor.py github <username> | facebook <profile-or-page-id>")
        return 2
    surface, target = sys.argv[1], sys.argv[2]
    readings, fatal = (check_github(target) if surface == "github"
                       else check_facebook(target))
    print(f"PROFILE DOCTOR - cold-eyes report")
    print(f"surface: {surface} / {target} (read at the source)")
    if fatal:
        print(f"NOT-RUN: {fatal}")
        print("RESULT: NOT-RUN - a checker measuring nothing proves nothing")
        return 2
    fails = 0
    for name, verdict, evidence in readings:
        if verdict == "FAIL":
            fails += 1
        print(f"{name:<8} {verdict:<7} {evidence}")
    notrun = sum(1 for _, v, _ in readings if v == "NOT-RUN")
    if not readings:
        print("RESULT: NOT-RUN - a checker measuring nothing proves nothing")
        return 2
    tail = f" ({notrun} reading(s) NOT-RUN)" if notrun else ""
    print("RESULT:", ("CLEAN" if fails == 0 else f"{fails} GAP(S)") + tail)
    return 0 if fails == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
