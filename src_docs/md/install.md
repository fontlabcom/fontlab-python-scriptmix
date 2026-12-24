---
this_file: src_docs/md/install.md
tags:
  - Python
categories:
  - Guides
---

# Install the scripts

1. Download or clone the [Scriptmix repository](https://github.com/fontlabcom/fontlab-python-scriptmix).
1. Open `install.vfpy` in FontLab 9: double-click it, or drop it on the FontLab window.
1. Restart FontLab.
1. Open a font. Choose a tool from its category in the Scripts menu.

The installer adds the scripts and the packages they need. It also removes the
scripts of an earlier installation that are no longer in the pack. It keeps
your own scripts and any file you changed.

If you also use [FontLab Python Examples](https://github.com/fontlabcom/fontlab-python-examples), update Scriptmix first and Examples second. Some
scripts moved from Scriptmix to Examples. In the wrong order the Examples
installer stops and changes none of these scripts. A new Instamix then asks
you to update Scriptmix. The installer reuses a compatible Instamix with the
required installer functions. A standard release must be 1.0.21 or later.
An older Examples installer may show the message "refusing to
overwrite install conflicts" and tells you to move the files. Do not move them:
update Scriptmix, then run the Examples installer again.

On macOS the Scripts menu links to the files in the folder you downloaded or
cloned. Keep that folder where it is. After you pull changes or replace the
files, open `install.vfpy` again. Until then, new scripts are missing from the
menu and removed ones leave broken links. On Windows the installer copies the
files, so open `install.vfpy` again after every update.

See [Where did my script go?](moved.md) for the new locations of merged tools.

## FontLab App 1.2.45

The installer takes FontLab App from PyPI. On 24 December 2026 PyPI had App
1.2.44, which is too old for these scripts. If PyPI still has no version 1.2.45
or later, use the App repository instead:

1. Clone [fontlab-fontlabapp](https://github.com/fontlabcom/fontlab-fontlabapp) with Git into the folder that also holds Scriptmix. Keep the Git data: the installer reads the version from the tags.
1. Open `install.vfpy` of Scriptmix. It finds the App folder beside it and installs App from there.

## What the tools need

The scripts use FontLab's own Python 3.11. The installer declares FontLab
App 1.2.45 or later, Fly 1.2.0 or later, `fontTools` for trial copies and
`glyphsLib` for Font Audit. Font Audit also uses Glyport. Feature editors
need App's `fontedit` extra and FontLab's `fontpr` module. The TMetrics window
of **Metrics > Spacing Studio > Strings** (`fontlabapp.fontui.tmetrics`) needs
App's `fontport` extra.

## Copy the scripts by hand

Use this only if you cannot run the installer. You must then install the
packages above yourself.

1. Open FontLab's Scripts folder.
1. Move the old Scriptmix scripts listed below to a folder outside Scripts. If you leave them there, they stay in the menu. Keep your own scripts.
1. Copy the contents of this repository's `Scripts` folder into FontLab's Scripts folder. Replace the files that have the same name.
1. Keep the category folders. FontLab supports one folder level in the Scripts menu.
1. Restart FontLab.

### Old scripts to move away

Scriptmix 1.2.17 had these 160 scripts. They are no longer in the pack. If you
already installed a newer FontLab Python Examples, keep the scripts that
belong to it.

- **Anchors:** `Add Anchors From File.py`, `Auto Cursive Attachment Add Anchors.py`, `Auto Cursive Attachment Get Sample.py`, `Center Horizontally.py`, `Cloud View.py`, `Compatibility Report.py`, `Copy Anchors Between Fonts.py`, `Copy Anchors From Glyph.py`, `Copy Myanmar Anchors.py`, `Delete By Name.py`, `Derive Anchors From Components.py`, `Duplicate Anchor Rings.py`, `Duplicates Finder.py`, `Mark Attachment Preview.py`, `Mirror Across Masters.py`, `Optical Center.py`, `Place From Bounds.py`, `Remove Extraneous Mark Anchors.py`, `Rename Bulk.py`, `Round To Grid.py`, `Snap To Metrics.py`
- **Cleanup:** `Clear All Layer Backgrounds.py`, `Clear Master Backgrounds.py`, `Delete Stickers.py`, `Empty Layers.py`, `Select Unreferenced Glyphs.py`
- **Components:** `Align By Anchor.py`, `Build From Recipes.py`, `Compatibility.py`, `Component Graph.py`, `Copy Offsets Between Masters.py`, `Count Badges.py`, `Decompose Named Components.py`, `Decompose Serif Components.py`, `Decompose.py`, `Dump Component Recipes.py`, `Make Lower Unicase.py`, `Missing Bases.py`, `Nested Finder.py`, `Replace Reference.py`, `Report.py`, `Set Component Locations.py`, `Set Default Figures.py`, `Unlock Lock.py`, `Where Used.py`
- **Contours:** `TGlyph Window.py`
- **Features:** `Feature Explorer.py`
- **Font Info:** `Font Metrics.py`
- **Font UI Lab:** `Anchor and Component Inspector.py`, `Batch UFO Recipe Workbench.py`, `Designspace Source Comparison.py`, `Detached Transform Preview.py`, `Feature Source and Proof.py`, `Font Info and Vertical Metrics.py`, `Glyph Browser and Metrics.py`, `Interpolation Preview.py`, `Kerning Group Explorer.py`, `Kerning Proof Workbench.py`, `Master Compatibility Browser.py`, `Master Width Comparison.py`, `Node Counts Across Masters.py`, `Open Fonts and Master Overview.py`, `Representation and Notification Explorer.py`, `Tabular Width Audit.py`, `UFO Roundtrip Inspector.py`, `Unicode and Glyph Order Explorer.py`
- **Guides:** `Clear Glyph Guides.py`, `Copy Guides Between Masters.py`, `Font Guides Panel.py`, `Grid Generator.py`, `Guide List Editor.py`, `Metric Reference Lines.py`, `Perpendicular Guides.py`, `Suggest Zones From Overshoots.py`
- **Kerning:** `Kerning Proof.py`
- **Masters:** `Common Glyphs.py`, `Compatibility Check.py`, `Copy Layer Between Masters.py`, `Copy Outline To Mask.py`, `Deliver Glyphs.py`, `Duplicate Current Layer.py`, `Glyph Weight Chart.py`, `Interpolation Preview.py`, `Italic Angle.py`, `Layer Cleanup.py`, `Master Switcher.py`, `Master Text Comparison.py`, `Master Twins.py`, `Overview.py`, `Restore Backup Layer.py`, `Select Different Colour.py`, `Selection To All Backgrounds.py`, `Set Intermediate Layer.py`, `Show All Layers.py`, `Sync Sidebearings.py`, `Transform Background.py`, `Width Chart.py`
- **Metrics:** `Zero-Width Marks.py`
- **Names:** `Glyph Browser.py`
- **Proof:** `Bracket Layers and Components.py`, `Character Map.py`, `Context Proof.py`, `Glyphs Between Lining Figures.py`, `Glyphs Between Lowercase.py`, `Glyphs Between Oldstyle Figures.py`, `Glyphs Between Uppercase.py`, `Glyphs Surrounded by H.py`, `Glyphs Surrounded by HHOHH.py`, `Glyphs Surrounded by I.py`, `Glyphs Surrounded by Nnonn.py`, `Hoefler Lowercase.py`, `Hoefler Uppercase.py`, `KernKing.py`, `KernSym.py`, `Random Lowercase Nontext.py`, `Random Lowercase Words.py`, `Random Numbers.py`, `Random Title Nontext.py`, `Random Title Words.py`, `Random Uppercase Nontext.py`, `Random Uppercase Words.py`, `Real English Text.py`, `Real Spanish Text.py`, `Tallest and Shortest.py`, `Text By Master.py`, `Text Filter.py`, `Waterfall.py`, `Word Finder.py`
- **Reports:** `Bracket Layers and Components.py`, `Case Coverage.py`, `Categories to XML Lib Key.py`, `Close But No Cigar.py`, `Compare Open Font Revisions.py`, `Dangerous Offcurves.py`, `Dump to Svg Path Commands.py`, `Empty Glyphs.py`, `Event Log.py`, `Font Overview.py`, `Glyph Table CSV.py`, `Label Statistics.py`, `Master Node Compatibility Report.py`, `Master Structure Audit.py`, `Metric Reports.py`, `Nodes Near Zones App.py`, `Nodes Near Zones.py`, `Open Contours App.py`, `Open Contours.py`, `Point Counter (Master Layers).py`, `Point Counter.py`, `Report Composite Differences.py`, `Report Glyph Set Differences.py`, `Sidebearing Direction Marker.py`, `Smallcap Consistency.py`, `Unicode Coverage.py`, `Vertical Metrics Reporter.py`, `Why You Not Compatible.py`
- **Utilities:** `Find Font Files.py`, `Reference Image Viewer App.py`, `Reference Image Viewer.py`, `Text Holder.py`

## First steps

Start with **Reports > Font Audit > Overview** to inspect the font. Read the script's
description before you run an editor. Test edits on a copy of the font.

When you finish, click **Close** in the tool's window.
