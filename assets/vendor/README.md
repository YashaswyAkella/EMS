# Third-party libraries

The site loads no code from other servers. The two libraries it uses are copied here, unchanged, from their npm
packages.

| Library | Version | Used for | Files (from the package's folder) | Licence |
|---|---|---|---|---|
| [pdf.js](https://mozilla.github.io/pdf.js/) (npm `pdfjs-dist`) | 4.10.38 | reading a PDF on the *Make a dataset* page | `pdfjs-4.10.38/pdf.min.mjs`, `pdfjs-4.10.38/pdf.worker.min.mjs` (`build/`) | Apache-2.0, see `pdfjs-4.10.38/LICENSE` |
| [Mermaid](https://mermaid.js.org/) (npm `mermaid`) | 10.9.8 | drawing the diagrams on the paper pages | `mermaid-10.9.8/mermaid.min.js` (`dist/`) | MIT, see `mermaid-10.9.8/LICENSE` |

Notes:

- Mermaid's bundle also contains the open-source libraries it depends on (among them d3, DOMPurify, js-yaml and
  elkjs), each under its own licence (ISC, Apache-2.0, MIT, EPL-2.0). The mermaid package on npm lists them.
- The npm package of Mermaid 10.9.8 carries no LICENSE file. `mermaid-10.9.8/LICENSE` is the project's MIT licence as
  shipped in Mermaid 10.9.1.
- Mermaid 10.9.8 is the last patch release of the 10.9 line; the site used 10.9.1 from a CDN before these copies.

The files were downloaded from jsDelivr on 2026-12-04 and matched the SHA-256 hashes that both jsDelivr and unpkg
publish for these packages. `SHA256SUMS` records them: `python check_all.py` verifies them, or run
`shasum -a 256 -c SHA256SUMS` in this folder. `check_all.py` also fails if a file in this folder is missing from
`SHA256SUMS`, or if a page, script or style sheet of the site loads anything from another server.

## Updating a library

1. Download the new files from `https://cdn.jsdelivr.net/npm/<package>@<version>/<path>` into a new folder named
   `<library>-<version>`, with the package's `LICENSE`.
2. Point `MERMAID_JS` in `build_site.py`, or `PDFJS` in `assets/make-ui.js`, at the new folder, and delete the old one.
3. In this folder, run `shasum -a 256 */* > SHA256SUMS`.
4. Run `python build_site.py` and `python check_all.py`, then check a paper page's diagrams and the PDF route of the
   *Make a dataset* page in a browser.
