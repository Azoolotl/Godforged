#!/usr/bin/env python3
"""Apply focused Minecraft 1.21.11 Yarn API compatibility fixes to GODFORGED source.

The changes are name/signature migrations only. Ability calculations, cooldowns,
damage, targeting rules, particles, sounds, and gameplay state are not rewritten.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: patch-source.py <extracted-godforged-project>")

root = Path(sys.argv[1]).resolve()
java_root = root / "src" / "main" / "java"
if not (root / "build.gradle").is_file() or not java_root.is_dir():
    raise SystemExit(f"Not a GODFORGED Gradle source directory: {root}")

changed = 0

# Entity#getPos() was renamed to Entity#getEntityPos() in the 1.21.11 Yarn API.
# Targeting.java is handled separately because HitResult#getPos() remains valid.
for path in java_root.rglob("*.java"):
    if path.name == "Targeting.java":
        continue
    source = path.read_text(encoding="utf-8")
    count = source.count(".getPos()")
    if count:
        path.write_text(source.replace(".getPos()", ".getEntityPos()"), encoding="utf-8")
        changed += count

targeting = java_root / "dev" / "azoolotl" / "godforged" / "entity" / "Targeting.java"
source = targeting.read_text(encoding="utf-8")
for old, new in (("e.getPos()", "e.getEntityPos()"), ("p.getPos()", "p.getEntityPos()")):
    count = source.count(old)
    if count:
        source = source.replace(old, new)
        changed += count
# HitResult is not an Entity: retain its original getPos() call.
targeting.write_text(source, encoding="utf-8")

# These two variables are also raycast results, not entities. Restore their
# HitResult/BlockHitResult position accessor after the broad Entity migration.
for relative in (
    "ability/AzureVoidAbilities.java",
    "ability/CataclysmAbilities.java",
):
    path = java_root / "dev" / "azoolotl" / "godforged" / relative
    source = path.read_text(encoding="utf-8")
    if source.count("hit.getEntityPos()") != 1:
        raise SystemExit(f"Expected exactly one raycast hit position in {relative}")
    path.write_text(source.replace("hit.getEntityPos()", "hit.getPos()"), encoding="utf-8")
    changed -= 1

compat = java_root / "dev" / "azoolotl" / "godforged" / "util" / "Compat.java"
source = compat.read_text(encoding="utf-8")
if "import net.minecraft.entity.Entity;" in source and "import net.minecraft.command.permission.Permission;" not in source:
    source = source.replace(
        "import net.minecraft.entity.Entity;",
        "import net.minecraft.command.permission.Permission;\n"
        "import net.minecraft.command.permission.PermissionLevel;\n"
        "import net.minecraft.entity.Entity;",
    )
source = source.replace(
    "return source.hasPermissionLevel(2);",
    "return source.getPermissions().hasPermission(new Permission.Level(PermissionLevel.fromLevel(2)));",
)
source = source.replace(
    "        e.velocityModified = true;",
    "        // Keep the velocity unchanged while scheduling the 1.21.11 tracker update.\n"
    "        e.addVelocity(Vec3d.ZERO);",
)
compat.write_text(source, encoding="utf-8")

client = java_root / "dev" / "azoolotl" / "godforged" / "client" / "GodForgedClient.java"
source = client.read_text(encoding="utf-8").replace(
    "PositionedSoundInstance.master(", "PositionedSoundInstance.ui("
)
client.write_text(source, encoding="utf-8")

abilities = java_root / "dev" / "azoolotl" / "godforged" / "ability" / "GodforgedAbilities.java"
source = abilities.read_text(encoding="utf-8").replace(
    "Comparator.comparingDouble(e -> e.squaredDistanceTo(p))",
    "Comparator.comparingDouble((LivingEntity e) -> e.squaredDistanceTo(p))",
)
abilities.write_text(source, encoding="utf-8")

# Guard against silently building with any of the known obsolete API calls.
all_source = "\n".join(p.read_text(encoding="utf-8") for p in java_root.rglob("*.java"))
for obsolete in ("hasPermissionLevel(2)", "velocityModified", "PositionedSoundInstance.master("):
    if obsolete in all_source:
        raise SystemExit(f"Compatibility patch incomplete; obsolete API remains: {obsolete}")
if "? end : h.getPos();" not in targeting.read_text(encoding="utf-8"):
    raise SystemExit("HitResult#getPos() was unexpectedly altered.")

print(f"Applied GODFORGED 1.21.11 compatibility patch ({changed} Entity position call(s) migrated).")
