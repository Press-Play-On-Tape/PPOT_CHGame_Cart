#!/usr/bin/env python3
"""Builds build/PPOT_Collection.chgame: the games on the PPOT website's CHGame
page (but those in LEAVE_OUT) in one cart, in folders named after the page's subheadings.

    git clone https://github.com/bateske/CHGame ~/path/to/CHGame     (once)
    python3 scripts/make_cart.py --sdk ~/path/to/CHGame
    (or set CHGAME_SDK to that folder)

The folders, the games in them and their order come from the website's
include/chgame_nav.php; each game's .chgame is the one its page links to. Those
copies carry the SD card files, which some of the projects' own builds lack.
LEAVE_OUT, USE_INSTEAD, NOT_ON_WEBSITE, TITLES and DESCRIPTIONS below are the exceptions.
To add a game, add it to the website (or to NOT_ON_WEBSITE) and run this again.
"""
import argparse
import html
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Menu titles to use instead of the one in the game's own .chgame, by game id.
TITLES = {"buttonstrail": "DARK TRAILS"}       # as its title screen and the website have it

# Descriptions to use instead, by game id: this one keeps trademarked names off the cart.
DESCRIPTIONS = {"the-ghost-hunter": "A first person maze chase. Run the maze eating every pellet while four ghosts "
                                    "hunt you down, until a power pill turns the tables."}

# Games on the website that are kept off the cart, by game id.
LEAVE_OUT = {"karateka", "dark-and-under-2"}

# Website .chgame files to swap for a project's own build (a path beside this project's folder).
USE_INSTEAD = {"MrBlinkysRevenge_CH.chgame": "TheGhostHunter_CH/build/TheGhostHunter_CH.chgame"}

# Games that aren't on the website yet: (folder, a project's own build beside this project's folder,
# the website .chgame it goes before). Once the website lists the same game, its copy is used instead.
NOT_ON_WEBSITE = [("ADVENTURE", "BananaDash_CH/build/Bananas_CH.chgame", "ChakanaChallenge_CH.chgame"),
                  ("PUZZLES", "LavaAndAqua_CH/build/LavaAndAqua_CH.chgame", "LeWord_CH.chgame")]


def without_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def site_games(site):
    """[(folder, .chgame path)] in the website's order."""
    nav = without_comments((site / "include" / "chgame_nav.php").read_text(encoding="utf-8", errors="replace"))
    out, folder = [], None
    for heading, page in re.findall(r'<h3>([^<]+)</h3>(?!</a>)|href="[^"]*?(chgame_\w+\.php)"', nav):
        if heading:
            folder = html.unescape(heading).strip().upper()
            continue
        if folder is None:
            sys.exit(f"{page} is listed before any subheading")
        text = without_comments((site / page).read_text(encoding="utf-8", errors="replace"))
        carts = sorted(set(re.findall(r"chgame/([\w.-]+\.chgame)", text)))
        if len(carts) != 1:
            sys.exit(f"{page} should link to one .chgame, found {carts}")
        out.append((folder, site / "chgame" / carts[0]))
    if not out:
        sys.exit("no games found in chgame_nav.php")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sdk", default=os.environ.get("CHGAME_SDK"), help="the CHGame repository")
    ap.add_argument("--site", default=str(pathlib.Path.home() / "Sites" / "ppot"), help="the PPOT website's folder")
    ap.add_argument("--out", default=str(ROOT / "build" / "PPOT_Collection.chgame"))
    a = ap.parse_args()
    if not a.sdk or not (pathlib.Path(a.sdk).expanduser() / "tools" / "chcart").is_dir():
        sys.exit("give the CHGame repository: --sdk DIR or CHGAME_SDK (it has tools/chcart)")
    sys.path.insert(0, str(pathlib.Path(a.sdk).expanduser() / "tools"))
    import covers
    from chcart import model, picture, zipio

    site = pathlib.Path(a.site).expanduser()
    listed = site_games(site)
    on_site = {game.id for _, p in listed for game in zipio.load(p).games}
    for folder, build, before in NOT_ON_WEBSITE:
        path = ROOT.parent / build
        if on_site & {game.id for game in zipio.load(path).games}:
            print(f"{path.name}: now on the website, using its copy")
            continue
        print(f"{path.name}: not on the website, using {build}")
        spots = [i for i, (f, p) in enumerate(listed) if f == folder and p.name == before]
        ends = [i + 1 for i, (f, _) in enumerate(listed) if f == folder]        # last, if that game has gone
        listed.insert((spots or ends[-1:] or [len(listed)])[0], (folder, path))
    games = []
    for folder, path in listed:
        if path.name in USE_INSTEAD:
            print(f"{path.name}: using {USE_INSTEAD[path.name]}")
            path = ROOT.parent / USE_INSTEAD[path.name]
        for game in zipio.load(path).games:
            if game.id in LEAVE_OUT:
                print(f"left out: {game.title}")
                continue
            game.folder = folder
            game.title = TITLES.get(game.id, game.title)
            game.description = DESCRIPTIONS.get(game.id, game.description)
            if game.cart_image and not picture.ready(game.cart_image):   # too many colours for the menu
                game.cart_image, _ = picture.convert(game.cart_image)
                print(f"picture reduced to the menu's colours: {game.title}")
            games.append(game)

    cart = model.Cart(title="Press Play On Tape", author="Press Play On Tape", version="1.0.0",
                      description="The Press Play On Tape collection for the CHGame.",
                      url="http://www.bloggingadeadhorse.com/ppot/chgame.php", games=games)
    for folder in dict.fromkeys(g.folder for g in games):
        cart.folder_covers[folder] = covers.folder_cover(folder)
    cart.cover = covers.cart_cover()
    pictures = ROOT / "art" / "covers"          # to look at; the cart has its own copies
    pictures.mkdir(parents=True, exist_ok=True)
    for name, png in [("Cart", cart.cover)] + list(cart.folder_covers.items()):
        (pictures / f"{name.replace(' ', '_')}.png").write_bytes(png)

    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    zipio.write(cart, out)

    issues = []
    zipio.load(out, issues)                     # checks it against the spec; raises on an error
    for i in issues:
        print(f"  {i}")
    for folder in dict.fromkeys(g.folder for g in games):
        print(f"{folder}: " + ", ".join(g.title for g in games if g.folder == folder))
    print(f"{out}: {len(games)} games, {out.stat().st_size} B")
    for path in sorted(set((site / "chgame").glob("*.chgame")) - {p for _, p in listed}):
        print(f"not listed on the website, left out: {path.name}")


if __name__ == "__main__":
    main()
