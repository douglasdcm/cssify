#!/usr/bin/python

import re
import sys
from optparse import OptionParser

sub_regexes = {
    "tag": r"([a-zA-Z][a-zA-Z0-9]{0,10}|\*)",
    "attribute": r"[.a-zA-Z_:][-\w:.]*(\(\))?)",
    "value": r"\s*[\w/:][-/\w\s,:;.]*",
}

validation_re = (
    "(?P<node>"
    "("
    "^id\\([\"']?(?P<idvalue>%(value)s)[\"']?\\)"  # special case! id(idValue)
    "|"
    "(?P<nav>//?)(?P<tag>%(tag)s)"  # //div
    r"(\[("
    "(?P<matched>(?P<mattr>@?%(attribute)s=[\"'](?P<mvalue>%(value)s))[\"']"  # [@id="bleh"] and [text()="meh"]
    "|"
    "(?P<contained>contains\\((?P<cattr>@?%(attribute)s,\\s*[\"'](?P<cvalue>%(value)s)[\"']\\))"  # [contains(text(), "bleh")] or [contains(@id, "bleh")]
    r")\])?"
    r"(\[(?P<nth>\d+)\])?"
    ")"
    ")" % sub_regexes
)

prog = re.compile(validation_re)


class XpathException(Exception):
    pass


def cssify(xpath):
    """
    Get your XPATHs translated to css automatically! (don't go to crazy on what
    you want to translate, this script is smart but won't do your breakfast).
    """

    css = ""
    position = 0

    while position < len(xpath):
        node = prog.match(xpath[position:])
        if node is None:
            raise XpathException(f"Invalid or unsupported Xpath: {xpath}")
        log(f"node found: {node}")
        match = node.groupdict()
        log(f"broke node down to: {match}")

        if position != 0:
            nav = " " if match["nav"] == "//" else " > "
        else:
            nav = ""

        tag = "" if match["tag"] == "*" else match["tag"] or ""

        if match["idvalue"]:
            attr = f"#{match['idvalue'].replace(' ', '#')}"
        elif match["matched"]:
            if match["mattr"] == "@id":
                attr = f"#{match['mvalue'].replace(' ', '#')}" 
            elif match["mattr"] == "@class":
                attr = f".{match['mvalue'].replace(' ', '.')}"
            elif match["mattr"] in ["text()", "."]:
                attr = f":contains(^{match['mvalue']}$)"
            elif match["mattr"]:
                if match["mvalue"].find(" ") != -1:
                    mvalue = match["mvalue"]
                    match["mvalue"] = f'"{mvalue}"' 
                attr = f"[{match['mattr'].replace('@', '')}={match['mvalue']}]"
        elif match["contained"]:
            if match["cattr"].startswith("@"):
                attr = f"[{match['cattr'].replace('@', '')}*={match['cvalue']}]"
            elif match["cattr"] == "text()":
                attr = f":contains({match['cvalue']})"
        else:
            attr = ""

        if match["nth"]:
            nth = f":nth-of-type({match['nth']})"
        else:
            nth = ""

        node_css = nav + tag + attr + nth

        log(f"final node css: {node_css}")

        css += node_css
        position += node.end()
    else:
        css = css.strip()
        return css


if __name__ == "__main__":
    usage = "usage: %prog [options] XPATH"
    parser = OptionParser(usage)
    parser.add_option(
        "-v",
        "--verbose",
        action="store_true",
        dest="verbose",
        default=False,
        help="print status messages to stdout",
    )

    (options, args) = parser.parse_args()

    if options.verbose:

        def log(msg):
            print(f"> {msg}")

    else:

        def log(msg):
            pass

    if len(args) != 1:
        parser.error("incorrect number of arguments")
    try:
        print(cssify(args[0]))
    except XpathException as e:
        print(e)
        sys.exit(1)
else:

    def log(msg):
        pass
