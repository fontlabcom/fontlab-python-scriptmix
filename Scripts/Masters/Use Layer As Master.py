# this_file: Scripts/Masters/Use Layer As Master.py
# SPDX-License-Identifier: Apache-2.0
"""Promote a displayed backup or alternate to replace its master drawing.

Show the layer you want in each selected Glyph window slot, then run the
command. The old master becomes a dated backup. Backgrounds move with their
drawings. Check interpolation afterwards. Undo reverses the swaps together.
Old backups with @ in the name are renamed first, in a separate step. So is
"Alt@x" if the glyph also has a layer "Alt". In that case undo only one step:
FontLab cuts layer names at @ when it undoes the rename. Unlock such layers
first.

Setup: App>=1.2.45 via Fly.

Credit:
    Behaviour after Pedro Arilla's Glyphs script "Use layer as master"
    (Apache-2.0). Independent rewrite. No source code was copied.
"""

from collections.abc import Collection, Sequence
from datetime import datetime
from time import monotonic
from typing import Any

TITLE = "Use Layer As Master"
STAMP_FORMAT = "%H:%M:%S, %d/%m/%y"
DEADLINE_SECONDS = 2.0


def mask_name_for(layer_name: str, masters: Sequence[str]) -> str:
    """Return the mask layer name FontLab expects for a body layer name.

    A single-master font keeps the mask of its master layer as plain "mask".
    Every other layer uses "mask.<layer name>".
    """
    if len(masters) == 1 and layer_name.lower() == masters[0].lower():
        return "mask"
    return f"mask.{layer_name}"


def _plain_backup(
    master: str, taken: Collection[str], suffix: str, masters: Sequence[str]
) -> str:
    """Return a free App backup name without "@" whose mask name is free too."""
    from fly.ap.masters.inspect.model import backup_layer_name

    owners = [name[5:] for name in taken if name.lower().startswith("mask.")]
    return backup_layer_name(master, [*taken, *owners], suffix, masters)


def _free_name(name: str, taken: Collection[str]) -> str:
    """Return `name`, or `name (2)` and so on. Its mask name is free too."""
    used = {other.lower() for other in taken}
    free, number = name, 2
    while free.lower() in used or f"mask.{free}".lower() in used:
        free, number = f"{name} ({number})", number + 1
    return free


def plan_swap(
    master: str,
    chosen: str,
    taken: Collection[str],
    stamp: str,
    masters: Sequence[str],
    masks: tuple[bool, bool],
) -> list[tuple[str, str, str]]:
    """Return renames [(role, old name, new name)] in a safe order.

    `master` is the master layer name, `chosen` the layer to promote, `taken`
    all layer names of the glyph, `masks` tells if (master, chosen) own a mask.
    Raise ValueError when a new name would clash. Names are compared without case.
    """
    used = {name.lower() for name in taken}
    backup = _plain_backup(master, taken, stamp, masters)
    steps = []
    if masks[0]:
        steps.append(
            (
                "master mask",
                mask_name_for(master, masters),
                mask_name_for(backup, masters),
            )
        )
    steps.append(("master", master, backup))
    if masks[1]:
        steps.append(
            (
                "chosen mask",
                mask_name_for(chosen, masters),
                mask_name_for(master, masters),
            )
        )
    steps.append(("chosen", chosen, master))
    for role, old, new in steps:
        used.discard(old.lower())
        if new.lower() in used:
            raise ValueError(f"The {role} cannot take the name '{new}': it is in use.")
        used.add(new.lower())
    return steps


def _valid(layer: Any) -> bool:
    """True for a real native layer object."""
    return layer is not None and not layer.isNull and layer.isValid


def _mask_of(layer: Any, masters: Sequence[str]) -> Any | None:
    """Only a separate mask needs its own rename, even when an embedded one hides it."""
    from fly.ap.masters.background.mask import separate

    mask = separate(layer)
    if mask is None:
        return None
    if mask.isLocked or mask.autoLayer:
        raise ValueError(f"The background of '{layer.name}' is locked or automatic.")
    expected = mask_name_for(str(layer.name), masters)
    if str(mask.name).lower() != expected.lower():
        raise ValueError(
            f"The background of '{layer.name}' is named '{mask.name}', not '{expected}'."
        )
    return mask


def _without_at(
    glyph: Any, taken: Sequence[str], masters: Sequence[str]
) -> list[tuple[Any, str]]:
    """Return [(layer or mask, plain name)] for the "@" layers that Undo can cut.

    These are old backups, and other layers whose name cut at "@" is in use.
    Raise ValueError for a locked one with a used name. The rule is the same as
    in App's Layer Manager (studios/layer_manager/_use_master.py).
    """
    from fly.ap.masters.background.mask import separate
    from fly.ap.masters.inspect.model import backup_master

    cut = [
        (name if layer.autoLayer else name.split("@", 1)[0]).lower()
        for layer in glyph.layers
        for name in [str(layer.name)]
    ]
    renames, used = [], list(taken)
    for layer, base in zip(glyph.layers, cut, strict=True):
        name = str(layer.name)
        if "@" not in name or layer.isMaskLayer or layer.isService or layer.autoLayer:
            continue
        clash = cut.count(base) > 1
        if layer.isLocked:
            if clash:
                raise ValueError(f"Unlock '{name}' first.")
            continue
        master = backup_master(name, masters)
        if master is None and not clash:
            continue
        stem, suffix = name.split("@", 1)
        suffix = suffix.replace("@", "_").strip() or "old"
        if master is None:
            plain = _free_name(f"{stem} {suffix}", used)
        else:
            plain = _plain_backup(master, used, suffix, masters)
        used.append(plain)
        mask = separate(layer)
        expected = mask_name_for(name, masters)
        if mask is not None and str(mask.name).lower() == expected.lower():
            if mask.isLocked or mask.autoLayer:
                raise ValueError(f"The background of '{name}' is locked or automatic.")
            renames.append((mask, mask_name_for(plain, masters)))
        renames.append((layer, plain))
    return renames


def plan() -> list[dict[str, Any]]:
    """Check every selected layer and plan its swap. Raise before any change."""
    from fly.ap.masters.layers.selection import capture
    from fly.ap.masters.inspect.model import associated_master, backup_master
    from fly.ap.core.scripting import current_package

    selection = capture(monotonic() + DEADLINE_SECONDS, editing=True)
    package = current_package()
    if package is None or not selection.occurrences:
        raise ValueError("Select a glyph first.")
    masters = tuple(str(name) for name in package.masters)
    stamp = datetime.now().astimezone().strftime(STAMP_FORMAT)
    jobs, seen = [], set()
    for item in selection.occurrences:
        if item.glyph_id in seen:
            raise ValueError(f"'{item.glyph_name}' is selected twice; select it once.")
        seen.add(item.glyph_id)
        master = associated_master(item.layer_name, masters) or backup_master(
            item.layer_name, masters
        )
        if master is None:
            raise ValueError(
                f"Layer '{item.layer_name}' of '{item.glyph_name}' belongs to no master."
            )
        if item.layer_name == master:
            raise ValueError(
                f"Layer '{item.layer_name}' of '{item.glyph_name}' is already the master layer."
            )
        chosen, old = item.layer, item.glyph.findLayer(master)
        if not _valid(old):
            raise ValueError(f"'{item.glyph_name}' has no master layer '{master}'.")
        for layer in (chosen, old):
            if (
                layer.isMaskLayer
                or layer.isService
                or layer.autoLayer
                or layer.isLocked
            ):
                raise ValueError(
                    f"Layer '{layer.name}' of '{item.glyph_name}' is locked, automatic, "
                    "a mask or a service layer."
                )
            if _valid(layer.getImgLayer(False)):
                raise ValueError(
                    f"Layer '{layer.name}' has an image layer; not supported."
                )
        old_mask, new_mask = _mask_of(old, masters), _mask_of(chosen, masters)
        taken = [str(x.name) for x in item.glyph.layers]
        steps = plan_swap(
            master,
            item.layer_name,
            taken,
            stamp,
            masters,
            (old_mask is not None, new_mask is not None),
        )
        targets = {
            "master": old,
            "chosen": chosen,
            "master mask": old_mask,
            "chosen mask": new_mask,
        }
        first = _without_at(
            item.glyph, [*taken, *(new for _, _, new in steps)], masters
        )
        jobs.append(
            {"glyph": item.glyph, "steps": steps, "targets": targets, "first": first}
        )
    return jobs


def apply_renames(
    jobs: Sequence[dict[str, Any]], *, disclosure: dict[str, Any] | None = None
) -> None:
    """Rename all planned layers in one history step.

    Old "@" backups first lose the "@" in a step of their own, so that Undo of
    the swap brings back names that FontLab can restore.
    """
    first = [(job["glyph"], job["first"]) for job in jobs if job["first"]]
    if first:
        _rename(first, f"Before {TITLE}", disclosure)
    swaps = [
        (job["glyph"], [(job["targets"][role], new) for role, _, new in job["steps"]])
        for job in jobs
    ]
    _rename(swaps, TITLE, disclosure)


def _rename(
    work: Sequence[tuple[Any, list[tuple[Any, str]]]],
    title: str,
    disclosure: dict[str, Any] | None,
) -> None:
    """Write one history step of (layer, new name). Restore names on failure.

    The shared App history commit refuses the whole run before any change when
    a glyph owns an automatic layer
    or is a base of one (also through manual composites).
    """
    import fly.ap.core.history.glyphs as history  # noqa: PLR0402 - fontlabapp.__getattr__ is native
    from fly.ap.core.scripting import current_package

    pairs = [pair for _, renames in work for pair in renames]

    def mutate() -> Sequence[Any]:
        done: list[tuple[Any, str]] = []
        try:
            for layer, new in pairs:
                old = str(layer.name)
                layer.name = new
                done.append((layer, old))
                if str(layer.name) != new:
                    raise RuntimeError(
                        f"FontLab kept the name '{layer.name}' instead of '{new}'."
                    )
        except Exception:
            for layer, old in reversed(done):
                layer.name = old
            raise
        return ()

    layers, glyphs = [layer for layer, _ in pairs], [glyph for glyph, _ in work]
    facts = history.scan_auto_facts(current_package())
    _done = history.commit(
        title, layers, glyphs, mutate, operation="geometry", facts=facts
    )
    import fly.ap.core.edit_guards as _guards

    _guards.disclose(_done, disclosure)


def run(*, disclosure: dict[str, Any] | None = None) -> list[str]:
    """Plan all swaps, then apply them. Return one message per glyph."""
    jobs = plan()
    import fly.ap.core.edit_guards as _guards

    captured = {"pending_updates": (), "pending_note": ""}
    apply_renames(jobs, disclosure=captured)
    _guards.disclose(captured, disclosure)
    return [
        _guards.append_note(
            f"{job['glyph'].name}: '{job['steps'][-1][1]}' is now the master layer"
            + (
                ". The @ was first removed from old backup names. Undo only one step: "
                "FontLab cuts layer names at @ when it undoes that rename"
                if job["first"]
                else ""
            ),
            captured,
        )
        for job in jobs
    ]


def main() -> None:
    """Menu entry. Print each result or the reason for a refusal."""
    try:
        for line in run(disclosure={}):
            print(f"{TITLE}: {line}")
    except (ValueError, RuntimeError, TimeoutError) as error:
        print(f"{TITLE}: {error}")


if __name__ == "__main__":
    main()
