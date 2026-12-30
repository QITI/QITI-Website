New Hugo website for QITI lab.

[![github pages](https://github.com/QITI/QITI-Website/actions/workflows/gh-pages.yml/badge.svg)](https://github.com/QITI/QITI-Website/actions/workflows/gh-pages.yml)

To run a local copy:
* Install Hugo, the same version as in .github/workflows/gh-pages.yml (currently 0.173.2): https://github.com/gohugoio/hugo/releases
* Clone this repo into any directory (no theme or submodule needed; everything is in this repo)
* From the root of the repo, run $ hugo server -D
* Open any browser and navigate to the address in the output from hugo

Publishing:
* Every push to master rebuilds the site and publishes it to the gh-pages branch, which GitHub Pages serves.
* Pages with "draft: true" in their front matter are shown locally (hugo server -D) but are NOT published.
  New pages created with "hugo new" start as "draft: false"; set "draft: true" to keep a page off the live site.



Colour palette:

The colour palette of the website is derived from the ion images ('inferno' theme). The primary colours are shown in "QITI_ions_color_palette.PNG". 



TO DO:

1. Change default background color of the webpages.
2. Remove space at the bottom of home page (after the recent publications section) - done, options in baseof.html
3. Bottom padding for short pages, such as individual members without much content. 
4. "Top of the page button", e.g. in Publication-sections. A floating button would be ideal. 
5. Page highlighting co-op work
6. Resources page - Ion spectrum, collection of important papers, list of other groups



TIPS:

1. Repeating-linear-gradient in background: 

   ! <div style="background: repeating-linear-gradient(45deg,
     rgb(80,76,85) 0%, rgb(80,76,85) 10%, rgb(225,217,187) 100%)">

2. 

   <div style="background: repeating-linear-gradient(45deg,
     rgb(80,76,85) 0%, rgb(80,76,85) 10%, rgb(225,217,187) 100%)">

