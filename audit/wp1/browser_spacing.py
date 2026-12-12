"""Probe whitespace and discretionary breaks in headless Chromium using local WOFF2."""
import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from regression import stems


PROBE = r"""async source => {
  const face = await new FontFace('AuditFace', 'url(data:font/woff2;base64,' + source + ')').load();
  document.fonts.add(face);
  const measure = document.createElement('canvas').getContext('2d');
  measure.font = '36px AuditFace';

  function render(id, text, width, positions) {
    const block = document.createElement('div');
    block.id = id;
    block.textContent = text;
    block.style.cssText = 'font:36px/40px AuditFace, monospace; font-synthesis:none; hyphens:manual';
    block.style.width = width + 'px';
    document.body.append(block);

    function bounds(index) {
      const range = new Range();
      range.setStart(block.firstChild, index);
      range.setEnd(block.firstChild, index + 1);
      const rect = [...range.getClientRects()].find(rect => rect.width > 0)
                   ?? range.getBoundingClientRect();
      return {line: Math.round((rect.top - block.getBoundingClientRect().top) / 40),
              width: rect.width};
    }
    return {lineCount: block.offsetHeight / 40, characters: positions.map(bounds)};
  }

  const width = measure.measureText('lead A').width + 1;
  const hyphenWidth = Math.max(measure.measureText('soft‐').width,
                               measure.measureText('hyphenation').width) + 1;
  return {
    space: render('space', 'lead A B', width, [5, 6, 7]),
    nbsp: render('nbsp', 'lead A\u00a0B', width, [5, 6, 7]),
    narrowNbsp: render('narrowNbsp', 'lead A\u202fB', width, [5, 6, 7]),
    softHyphenWide: render('softHyphenWide', 'soft\u00adhyphenation', 1000, [3, 4, 6]),
    softHyphenWrapped: render('softHyphenWrapped', 'soft\u00adhyphenation', hyphenWidth, [3, 4, 6]),
  };
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    args = parser.parse_args()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        page = browser.new_page()
        devtools = page.context.new_cdp_session(page)
        devtools.send("DOM.enable")
        devtools.send("CSS.enable")
        results = {}
        for stem in stems():
            page.goto("about:blank")
            font = base64.b64encode((args.directory / f"{stem}.woff2").read_bytes()).decode()
            result = page.evaluate(PROBE, font)
            root_node = devtools.send("DOM.getDocument")["root"]["nodeId"]
            for node, row in result.items():
                node_id = devtools.send("DOM.querySelector", {"nodeId": root_node,
                                                              "selector": "#" + node})["nodeId"]
                row["fonts"] = devtools.send("CSS.getPlatformFontsForNode", {"nodeId": node_id})["fonts"]
            results[stem] = result
        print(json.dumps({"chromium": browser.version, "fonts": results}, indent=2))
        browser.close()


if __name__ == "__main__":
    main()
